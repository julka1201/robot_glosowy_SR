/*
 * automat.c
 *
 *  Created on: 16 gru 2026
 *      Author: julka
 */
#include "automat.h"
#include "main.h"
#include "naped.h"


#define STOP_GDY_PRZESZKODA_W_ODL_PONIZEJ 20 //cm
#define LICZBA_POMIAROW_DO_DEBOUNCE 3

#define CZAS_JAZDY_DO_TYLU 1000
#define PREDKOSC_JAZDY_DO_TYLU 50
#define CZAS_SKRETU_90_LEWO_MS   650U
#define CZAS_SKRETU_90_PRAWO_MS  650U
#define WYPELNIENIE_SKRETU       90

typedef enum {POSTOJ, JAZDA_PRZOD, JAZDA_TYL, OBROT_LEWO, OBROT_PRAWO} stan_t;
static uint32_t czas_wejscia_w_stan=0;
static stan_t stan = POSTOJ;
static void przejscie_w_stan(stan_t nowy_stan, uint8_t predkosc);
static uint8_t flaga_przeszkody=0;

//w main wywolywana tylko gdy przyjdzie nowy pomiar odleglosci z czujnika (byla potrzebna bo obieg petli while w main jest czestszy niz aktualizacja odleglosci, ktora jest raz na 60ms i debounce by nic nie dal)
void automat_nowy_pomiar (uint16_t odleglosc){
	static uint8_t licznik_pomiarow_debounce=0;
	if (odleglosc < STOP_GDY_PRZESZKODA_W_ODL_PONIZEJ && odleglosc!=0){ //zerowa odeglosc->brak pomiaru/błędny pomiar (jest ignorowana, bo brak pewnosci co do przeszkody)
		licznik_pomiarow_debounce++;
		if (licznik_pomiarow_debounce==LICZBA_POMIAROW_DO_DEBOUNCE){
			flaga_przeszkody=1;
			licznik_pomiarow_debounce=0;
		}
	}
	else if (odleglosc!=0) {
		licznik_pomiarow_debounce=0;
		flaga_przeszkody=0;
	}
}
//typedef enum {BRAK, FORWARD, BACKWARD, LEFT, RIGHT, STOP} zdarzenie_t; w nagłówku

//UWAGA! POKI CO SERWO NA WPROST WIEC ZBYT MALA ODLEGLOSC HAMUJE TYLKO JAZDĘ DO PRZODU
void automat_update(uint8_t predkosc, zdarzenie_t zdarzenie){
	if (zdarzenie==STOP && stan!=POSTOJ){
		przejscie_w_stan(POSTOJ, 0);
	}
	//wypowiedzenie komendy w trakcie wykonywania tej samej komendy wydłuża jej wykonywanie
	else if (zdarzenie==FORWARD && flaga_przeszkody==0){
		przejscie_w_stan(JAZDA_PRZOD, predkosc);
	}
	else if (zdarzenie==BACKWARD){
		przejscie_w_stan (JAZDA_TYL, PREDKOSC_JAZDY_DO_TYLU);
	}
	else if (zdarzenie==LEFT){
		przejscie_w_stan (OBROT_LEWO, WYPELNIENIE_SKRETU);
	}
	else if (zdarzenie==RIGHT){
		przejscie_w_stan (OBROT_PRAWO, WYPELNIENIE_SKRETU);
	}
	switch (stan) { //switch juz po nowym stanie
	    case POSTOJ:
	        break;
	    case JAZDA_PRZOD:
			if (flaga_przeszkody){
				przejscie_w_stan(POSTOJ, 0);
			}
	        break;
	    case JAZDA_TYL:
			if ((HAL_GetTick()-czas_wejscia_w_stan)>=CZAS_JAZDY_DO_TYLU){
				przejscie_w_stan(POSTOJ, 0);
			}
	        break;
	    case OBROT_LEWO:
			if ((HAL_GetTick()-czas_wejscia_w_stan)>=CZAS_SKRETU_90_LEWO_MS){
				przejscie_w_stan(POSTOJ, 0);
			}
	    	break;
	    case OBROT_PRAWO:
			if ((HAL_GetTick()-czas_wejscia_w_stan)>=CZAS_SKRETU_90_PRAWO_MS) {
				przejscie_w_stan(POSTOJ, 0);
			}
	    	break;
	}
}

void przejscie_w_stan(stan_t nowy_stan, uint8_t predkosc){
	stan=nowy_stan;
	czas_wejscia_w_stan=HAL_GetTick();
	switch (nowy_stan){
		case JAZDA_PRZOD:
			forward(predkosc);
			break;
		case JAZDA_TYL:
			backward(predkosc);
			break;
		case OBROT_LEWO:
			left (predkosc);
			break;
		case OBROT_PRAWO:
			right (predkosc);
			break;
		case POSTOJ:
			stop();
			break;		
	}
}

