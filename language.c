#if defined(_WIN32)
#include <windows.h>

int nx_chinese_ui(void) {
    return PRIMARYLANGID(GetUserDefaultUILanguage()) == LANG_CHINESE;
}
#else
#include <strings.h>

// Only the primary language subtag of the first preference counts.
static int is_chinese(const char *tag) {
    if (!tag || strncasecmp(tag, "zh", 2) != 0) return 0;
    char end = tag[2];
    return !end || end == '-' || end == '_' || end == '.' || end == '@' || end == ':';
}

#if defined(__APPLE__)
#include <CoreFoundation/CFArray.h>
#include <CoreFoundation/CFLocale.h>
#include <CoreFoundation/CFString.h>

int nx_chinese_ui(void) {
    CFArrayRef languages = CFLocaleCopyPreferredLanguages();
    if (!languages) return 0;
    int chinese = 0;
    if (CFArrayGetCount(languages) > 0) {
        CFStringRef first = CFArrayGetValueAtIndex(languages, 0);
        char tag[128];
        if (CFStringGetCString(first, tag, sizeof(tag), kCFStringEncodingUTF8)) {
            chinese = is_chinese(tag);
        }
    }
    CFRelease(languages);
    return chinese;
}
#else
#include <stdlib.h>
#include <string.h>

int nx_chinese_ui(void) {
    const char *locale = getenv("LC_ALL");
    if (!locale || !*locale) locale = getenv("LC_MESSAGES");
    if (!locale || !*locale) locale = getenv("LANG");
    if (locale && (!strcmp(locale, "C") || !strcmp(locale, "POSIX"))) return 0;

    const char *languages = getenv("LANGUAGE");
    if (languages) {
        while (*languages == ':') ++languages;
        if (*languages) return is_chinese(languages);
    }
    return is_chinese(locale);
}
#endif
#endif
