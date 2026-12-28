"""An empty FAT32 card: the sectors to write. Windows itself refuses FAT32 above 32 GB, so this does not use its format command."""
import struct, time
S = 512; START = 8192        # the partition begins at 4 MB, like on a new SD card
def layout(size, label='KIWILASER', serial=None):
    """yields (position, bytes) for a whole disk of size bytes; nothing outside these is written. The boot sector goes last: a card that was pulled out is not half usable."""
    total = min(size // S, 2 ** 32 - 1) - START; per = 64 if total >= 16 * 2 ** 21 else 32 if total >= 8 * 2 ** 21 else 8     # 32, 16 or 4 KB clusters
    if total // per > 0x0FFFFFF0 - 2: per = 128
    if total // per < 70000: raise ValueError('The card is too small for FAT32.')
    # both tables end on a 4 MB line, so the files start on one
    fat = ((total // per + 2) * 4 + S - 1) // S; res = 32; r = (START + res + 2 * fat) % 8192; res += (8192 - r) % 8192
    if res > 65535: raise ValueError('The card is too large.')
    clusters = (total - res - 2 * fat) // per; serial = int(time.time()) & 0xFFFFFFFF if serial is None else serial; name = label.encode('ascii')[:11].ljust(11)
    boot = b'\xEB\x58\x90MSWIN4.1' + struct.pack('<HBHBHHBHHHII', S, per, res, 2, 0, 0, 0xF8, 0, 63, 255, START, total) + struct.pack('<IHHIHH12xBBBI', fat, 0, 0, 2, 1, 6, 0x80, 0, 0x29, serial) + name + b'FAT32   '
    boot = boot.ljust(510, b'\0') + b'\x55\xAA'; info = (b'RRaA'.ljust(484, b'\0') + b'rrAa' + struct.pack('<II', clusters - 1, 3)).ljust(508, b'\0') + b'\0\0\x55\xAA'; third = b'\0' * 510 + b'\x55\xAA'
    mbr = bytes(440) + struct.pack('<IH', serial, 0) + struct.pack('<B3sB3sII', 0, b'\xFE\xFF\xFF', 0x0C, b'\xFE\xFF\xFF', START, total) + bytes(48) + b'\x55\xAA'
    piece = 1 << 20; zero = bytes(piece); p = START * S
    yield 0, zero                                     # old partition tables
    end = size // S * S - piece; yield end, zero      # the second table of a GPT disk
    at = p + res * S; head = struct.pack('<III', 0x0FFFFFF8, 0x0FFFFFFF, 0x0FFFFFFF).ljust(S, b'\0')
    first = at + 2 * fat * S + per * S                # everything up to the end of the root folder is made empty
    q = p + 8 * S
    while q < first: n = min(piece, first - q); yield q, zero[:n]; q += n
    yield at, head; yield at + fat * S, head
    yield at + 2 * fat * S, (name + b'\x08').ljust(S, b'\0')
    yield p, boot + info + third + bytes(3 * S) + boot + info
    yield 0, mbr
