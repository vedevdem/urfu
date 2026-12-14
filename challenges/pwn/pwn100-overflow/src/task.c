/* pwn100 «Переполнение». Классическое переполнение буфера: read() читает больше,
 * чем вмещает buf, и затирает соседнее поле authorized. Если оно стало ненулевым —
 * программа печатает флаг. Поля в структуре идут по возрастанию адресов, поэтому
 * переполнение buf гарантированно доходит до authorized. Сборка: см. build.sh. */
#include <stdio.h>
#include <string.h>
#include <unistd.h>

static void print_flag(void) {
    FILE *f = fopen("/flag.txt", "r");
    char line[128];
    if (f && fgets(line, sizeof(line), f))
        printf("%s", line);
    else
        printf("flag.txt не найден — спросите организатора\n");
    if (f)
        fclose(f);
}

int main(void) {
    setvbuf(stdout, NULL, _IONBF, 0);
    struct {
        char buf[64];
        long authorized;
    } s;
    s.authorized = 0;

    printf("Введите кодовую фразу: ");
    read(0, s.buf, 200);            /* переполнение: читаем до 200 байт в буфер на 64 */

    if (s.authorized) {
        printf("Доступ открыт.\n");
        print_flag();
    } else {
        printf("Доступ закрыт.\n");
    }
    return 0;
}
