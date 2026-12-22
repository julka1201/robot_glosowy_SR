/*
 * automat.h
 *
 *  Created on: 16 gru 2026
 *      Author: julka
 */

#ifndef INC_AUTOMAT_H_
#define INC_AUTOMAT_H_

#include <stdint.h>
typedef enum {BRAK, FORWARD, BACKWARD, LEFT, RIGHT, STOP} zdarzenie_t;
void automat_nowy_pomiar (uint16_t odleglosc);
void automat_update(uint8_t predkosc, zdarzenie_t zdarzenie);
#endif /* INC_AUTOMAT_H_ */
