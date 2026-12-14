/* reverse100 «Строки». Пароль и флаг лежат в бинарнике открытым текстом —
 * их видно утилитой strings, реверсить ничего не нужно.
 * Сборка: см. build.sh (gcc без оптимизаций, символы не вырезаны). */
#include <stdio.h>
#include <string.h>

int main(void) {
    const char *password = "K3dr0_Str1ng_2026";
    const char *flag = "urfu{strings_reveal_secrets}";
    char buf[128];

    printf("Введите пароль: ");
    if (!fgets(buf, sizeof(buf), stdin))
        return 1;
    buf[strcspn(buf, "\n")] = 0;

    if (strcmp(buf, password) == 0)
        printf("Верно! Флаг: %s\n", flag);
    else
        printf("Неверно.\n");
    return 0;
}
