/* pwn200 «ret2win». Функция win() печатает флаг, но из программы не вызывается.
 * read() переполняет buf и позволяет перезаписать адрес возврата main() так,
 * чтобы управление ушло в win(). Бинарник собран без PIE — адрес win() фиксирован.
 * Сборка: см. build.sh. */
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
    printf("Как тебя зовут? ");
    read(0, buf, 256);             /* переполнение адреса возврата */
    printf("Привет!\n");
    return 0;
}
