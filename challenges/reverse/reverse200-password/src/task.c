/* reverse200 «Проверка пароля». Пароль открытым текстом НЕ хранится.
 * В бинарнике лежит массив target[i] = password[i] ^ (0x13 + i).
 * Программа так же преобразует введённую строку и сравнивает с target.
 * Верный пароль -> флаг urfu{<пароль>}. Реверсер инвертирует преобразование.
 * Сборка: см. build.sh. */
#include <stdio.h>
#include <string.h>

/* target[i] = password[i] ^ (0x13 + i); пароль: x0r_1s_n0t_h4rd */
unsigned char target[] = {
    0x6b, 0x24, 0x67, 0x49, 0x26, 0x6b, 0x46, 0x74,
    0x2b, 0x68, 0x42, 0x76, 0x2b, 0x52, 0x45
};
const unsigned int target_len = sizeof(target);

int main(void) {
    char buf[128];
    printf("Введите пароль: ");
    if (!fgets(buf, sizeof(buf), stdin))
        return 1;
    buf[strcspn(buf, "\n")] = 0;

    if (strlen(buf) != target_len) {
        printf("Неверно.\n");
        return 0;
    }
    for (unsigned int i = 0; i < target_len; i++) {
        if ((unsigned char)(buf[i] ^ (0x13 + i)) != target[i]) {
            printf("Неверно.\n");
            return 0;
        }
    }
    printf("Верно! Флаг: urfu{%s}\n", buf);
    return 0;
}
