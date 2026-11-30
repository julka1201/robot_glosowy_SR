/*
 * czujnik.h
 *
 *  Created on: Nov 29, 2026
 *      Author: julka
 */

#ifndef INC_CZUJNIK_H_
#define INC_CZUJNIK_H_
#include <stdint.h>
void czujnik_start (void);
uint16_t odczytaj_stan_echo (void);
void czujnik_trig (void);
uint16_t oblicz_odleglosc (void);
#endif /* INC_CZUJNIK_H_ */
