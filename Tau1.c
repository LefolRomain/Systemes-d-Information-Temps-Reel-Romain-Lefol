#define _CRT_SECURE_NO_WARNINGS

#include <stdio.h>
#include <stdlib.h>
#include <time.h>

int main(void)
{
    // Initialisation du générateur aléatoire
    srand((unsigned int)time(NULL));

    // Nombre de multiplications dans une exécution de tau1
    int nb_mult = 60000000;

    // Variable volatile pour éviter que le compilateur supprime les calculs
    volatile unsigned long long result = 0;

    // Tau1 : bloc de multiplications de grands nombres aléatoires
    for (int j = 0; j < nb_mult; j++)
    {
        unsigned long long a = 100000000ULL + rand() % 900000000ULL;
        unsigned long long b = 100000000ULL + rand() % 900000000ULL;

        result += a * b;
    }

    return 0;
}