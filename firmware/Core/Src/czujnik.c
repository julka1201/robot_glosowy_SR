/*
 * czujnik.c
 *
 *  Created on: Nov 29, 2026
 *      Author: julka
 */


#include "czujnik.h"
#include "main.h"
#define STALA_DO_ODLEGLOSCI 0.01716f
extern TIM_HandleTypeDef htim2;
volatile static uint8_t czekam_na_narastajace=1;
volatile static uint32_t stan_licznika_rising_edge=0;
volatile static uint32_t stan_licznika_falling_edge=0;
volatile static uint8_t pomiar_1_dystansu_gotowy = 0;
void czujnik_start (void){
	HAL_StatusTypeDef status_czujnik_start= HAL_TIM_IC_Start_IT(&htim2, TIM_CHANNEL_2);
	if (status_czujnik_start != HAL_OK){
		Error_Handler();
	}
	HAL_GPIO_WritePin(TRIGGER_GPIO_Port, TRIGGER_Pin, GPIO_PIN_RESET);
}
void czujnik_trig (void){
	HAL_GPIO_WritePin(TRIGGER_GPIO_Port, TRIGGER_Pin, GPIO_PIN_SET);
	uint32_t time1= __HAL_TIM_GET_COUNTER (&htim2);
	while (1){//impuls trigger ma być co najmniej 10 mikrosekkund
		uint32_t time2= __HAL_TIM_GET_COUNTER (&htim2);
		//1 tick = 1 mikrosekunda
		if (((uint16_t)(time2-time1))>=11){ // 11 ticków to 10 mikrosekund, >= na wypadek jakby po drodze wypadły jakieś przerwania (wtedy impuls bedzie dluzszy niz 10 mikrosekund)
			HAL_GPIO_WritePin(TRIGGER_GPIO_Port, TRIGGER_Pin, GPIO_PIN_RESET);
			czekam_na_narastajace=1;
			break;
		}
	}
}
uint16_t odczytaj_stan_echo (void){
	uint16_t aktualna_wartosc_flagi = pomiar_1_dystansu_gotowy;
	if (pomiar_1_dystansu_gotowy == 1){
		pomiar_1_dystansu_gotowy = 0;
	}
	return aktualna_wartosc_flagi; //zwraca pierwsza wartosc flagi, a w ciele ja zmienia
}
void HAL_TIM_IC_CaptureCallback (TIM_HandleTypeDef *htim){
	if (czekam_na_narastajace==1){
		stan_licznika_rising_edge = HAL_TIM_ReadCapturedValue(&htim2, TIM_CHANNEL_2);
		czekam_na_narastajace =0 ; //czeka na opadajace
	}
	else {
		stan_licznika_falling_edge = HAL_TIM_ReadCapturedValue(&htim2, TIM_CHANNEL_2);
		pomiar_1_dystansu_gotowy = 1;
		czekam_na_narastajace=1;
	}
}
uint16_t oblicz_odleglosc (void){
	uint16_t czas_calkowity=(uint16_t)(stan_licznika_falling_edge-stan_licznika_rising_edge); //w mikrosekundach; rzutowanie na wypadek, jakby licznik sie po drodze zwinął (wtedy wyszłaby liczba ujemna)
	uint16_t odleglosc = czas_calkowity * STALA_DO_ODLEGLOSCI;
	return odleglosc;
}
