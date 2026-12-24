/*
 * klasyfikator.c
 *
 *  Created on: 22 gru 2026
 *      Author: julka
 */
#include "klasyfikator.h"
#include <math.h>
void softmax(const float *wejscie, float *wyjscie, uint32_t n){ //n = AI_NETWORK_OUT_1_SIZE
    // 1. pętla: znajdź największy element (z_max)
    float z_max=wejscie[0]; //na wypadek jakby wszystkie miały być ujemne (nie "= 0")
    for (uint32_t i=0; i<n; i++){
        if (wejscie[i]>z_max){
            z_max=wejscie[i];
        }
    }
    // 2. pętla: wyjscie[i] = expf(wejscie[i] - z_max); i zsumować do zmiennej suma
    float suma=0;
    for (uint32_t i=0; i<n; i++){
        wyjscie[i] = expf(wejscie[i] - z_max);
        suma+=wyjscie[i];
    }
    // 3. pętla: wyjscie[i] = wyjscie[i] / suma
    for (uint32_t i=0; i<n; i++){
        wyjscie[i] = wyjscie[i]/suma;
    }
}
