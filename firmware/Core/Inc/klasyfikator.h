/*
 * klasyfikator.h
 * SOFTMAX, zapisuje prawdopodobieństwa rozpoznania poszczególnych klas przez sieć
 *  Created on: 22 gru 2026
 *      Author: julka
 */

#ifndef INC_KLASYFIKATOR_H_
#define INC_KLASYFIKATOR_H_
#include <stdint.h>
void softmax(const float *wejscie, float *wyjscie, uint32_t n);
#endif /* INC_KLASYFIKATOR_H_ */
