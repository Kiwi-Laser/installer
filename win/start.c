/* Kiwilaser Installer.exe: starts the window with the Python that lies beside it (app\python). Nothing is installed on the PC. */
#include <windows.h>
#include <wchar.h>
int WINAPI wWinMain(HINSTANCE a, HINSTANCE b, PWSTR args, int show) {
    static wchar_t me[4096], dir[4096], py[4096], cmd[16384]; DWORD code = 1;
    GetModuleFileNameW(NULL, me, 4096); wcscpy(dir, me); wchar_t *s = wcsrchr(dir, L'\\'); if (s) *s = 0;
    swprintf(py, 4096, L"%ls\\app\\python\\pythonw.exe", dir);
    if (GetFileAttributesW(py) == INVALID_FILE_ATTRIBUTES) {
        MessageBoxW(NULL, L"The installer is not complete.\n\nPlease unpack the whole zip file into a folder first (right click, \"Extract all\"), then start it from there.", L"Kiwilaser Installer", MB_ICONERROR); return 1; }
    swprintf(cmd, 16384, L"\"%ls\" -I \"%ls\\app\\gui.py\"", py, dir);
    STARTUPINFOW si = { sizeof si }; PROCESS_INFORMATION pi;
    if (!CreateProcessW(py, cmd, NULL, NULL, FALSE, 0, NULL, dir, &si, &pi)) { MessageBoxW(NULL, L"Windows could not start the installer (app\\python\\pythonw.exe). A virus scanner may have blocked it.", L"Kiwilaser Installer", MB_ICONERROR); return 1; }
    AllowSetForegroundWindow(pi.dwProcessId); WaitForSingleObject(pi.hProcess, INFINITE); GetExitCodeProcess(pi.hProcess, &code); return code;
}
