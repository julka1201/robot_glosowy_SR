/*
 * automat.c
 *
 *  Created on: 16 gru 2026
 *      Author: julka
 */
#include "automat.h"
#include "main.h"
#include "naped.h"

#define CZAS_STARTU 3000
#define STOP_GDY_PRZESZKODA_W_ODL_PONIZEJ 20 //cm
//TODO: zmieniac stan po np 3 pomiarach (a nie po 1 jak teraz) jesli w kazdym jest odleglosc ponizej tych 20, zeby pojedynczy bledny pomiar nie zatrzymal robota na stałe
void automat_update(uint16_t odleglosc, uint8_t predkosc){
	typedef enum {CZEKA_NA_START, JEDZIE, ZATRZYMANY} stan_t; //zatrzymany nie moze juz ruszyc
	static stan_t stan = CZEKA_NA_START;
	switch (stan) {
	    case CZEKA_NA_START:
	    	if (HAL_GetTick()>=CZAS_STARTU){
	    		forward (predkosc);
	    		stan=JEDZIE;}
	        break;
	    case JEDZIE:
	    	if (odleglosc<STOP_GDY_PRZESZKODA_W_ODL_PONIZEJ){
	    		stop();
	    		stan=ZATRZYMANY;
	    	}
	        break;
	    case ZATRZYMANY:
	        break;
	}
}


