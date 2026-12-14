/* reverse300 «Головоломка» (keygen-me). Программа просит 6-значный серийный номер
 * и проверяет три условия. Верный серийник -> программа декодирует и печатает флаг.
 * Флаг хранится как fl_enc[i] ^ 0x5A, открытым текстом его в файле нет.
 * Условия: num % 1337 == 1301, num % 9973 == 4996, сумма цифр == 23. Сборка: см. build.sh. */
#include <stdio.h>
#include <string.h>
#include <stdlib.h>

unsigned char fl_enc[] = {
    0x2f, 0x28, 0x3c, 0x2f, 0x21, 0x31, 0x3f, 0x23, 0x3d, 0x3f, 0x34, 0x05,
    0x39, 0x28, 0x2e, 0x05, 0x29, 0x35, 0x36, 0x2c, 0x3f, 0x28, 0x27
};
const unsigned int fl_len = sizeof(fl_enc);

int main(void) {
    char buf[64];
    printf("Введите серийный номер (6 цифр): ");
    if (!fgets(buf, sizeof(buf), stdin))
        return 1;
    buf[strcspn(buf, "\n")] = 0;

    if (strlen(buf) != 6) {
        printf("Неверный формат.\n");
        return 0;
    }
    int digit_sum = 0;
    for (int i = 0; i < 6; i++) {
        if (buf[i] < '0' || buf[i] > '9') {
            printf("Неверный формат.\n");
            return 0;
        }
        digit_sum += buf[i] - '0';
    }
    long num = atol(buf);

    if (num % 1337 == 1301 && num % 9973 == 4996 && digit_sum == 23) {
        char flag[64];
        for (unsigned int i = 0; i < fl_len; i++)
            flag[i] = fl_enc[i] ^ 0x5A;
        flag[fl_len] = 0;
        printf("Верно! Флаг: %s\n", flag);
    } else {
        printf("Неверный серийный номер.\n");
    }
    return 0;
}
