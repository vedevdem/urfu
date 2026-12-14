/* pwn300 «Записка». Две уязвимости вместе:
 * 1) printf(buf) без формат-строки -> утечка стека (%p), в т.ч. стековой канарейки;
 * 2) второй read переполняет буфер — но теперь есть канарейка (-fstack-protector-all),
 *    и, чтобы не сработала защита, в payload надо вернуть канарейку на место.
 * Затем перезаписываем адрес возврата адресом win(). Бинарник без PIE. Сборка: см. build.sh. */
#include <stdio.h>
#include <string.h>
#include <unistd.h>

void win(void) {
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
    char buf[64];

    printf("Оставьте сообщение: ");
    read(0, buf, 64);
    buf[63] = 0;
    printf("Вы написали: ");
    printf(buf);                   /* уязвимость формат-строки: утечка стека */
    printf("\n");

    printf("Дополнить сообщение? ");
    read(0, buf, 200);             /* переполнение при живой канарейке */
    printf("Готово.\n");
    return 0;
}
