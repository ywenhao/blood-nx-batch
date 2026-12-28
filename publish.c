// The output directory is always on the same volume as the staging area.
// Publish files and whole directories in one operation, without replacing
// an existing target even if another process created it after preflight.
#if defined(_WIN32)
#define WIN32_LEAN_AND_MEAN
#include <windows.h>

static wchar_t *to_wide(const char *path) {
    int length = MultiByteToWideChar(CP_UTF8, MB_ERR_INVALID_CHARS, path, -1, NULL, 0);
    if (!length) return NULL;
    wchar_t *buf = HeapAlloc(GetProcessHeap(), 0, (size_t)length * sizeof(wchar_t));
    if (buf && !MultiByteToWideChar(CP_UTF8, MB_ERR_INVALID_CHARS, path, -1, buf, length)) {
        HeapFree(GetProcessHeap(), 0, buf);
        return NULL;
    }
    return buf;
}

int nx_publish(const char *source, const char *target) {
    wchar_t *from = to_wide(source);
    wchar_t *to = to_wide(target);
    int result = 2;
    if (from && to) {
        if (MoveFileW(from, to)) result = 0;
        else {
            DWORD err = GetLastError();
            if (err == ERROR_ALREADY_EXISTS || err == ERROR_FILE_EXISTS) result = 1;
        }
    }
    if (from) HeapFree(GetProcessHeap(), 0, from);
    if (to) HeapFree(GetProcessHeap(), 0, to);
    return result;
}
#else
#define _GNU_SOURCE
#include <errno.h>
#include <fcntl.h>
#include <stdio.h>

int nx_publish(const char *source, const char *target) {
#if defined(__APPLE__)
    int result = renamex_np(source, target, RENAME_EXCL);
#else
    int result = renameat2(AT_FDCWD, source, AT_FDCWD, target, RENAME_NOREPLACE);
#endif
    if (result == 0) return 0;
    return errno == EEXIST || errno == ENOTEMPTY ? 1 : 2;
}
#endif
