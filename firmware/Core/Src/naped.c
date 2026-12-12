/*
 * naped.c
 *
 *  Created on: Nov 29, 2026
 *      Author: julka
 */
#include "naped.h"
#include "main.h"
extern TIM_HandleTypeDef htim1;
typedef enum { FORWARD, BACKWARD} direction_t;
#define PREDKOSC_MAX 100

// do kalibracji
#define CZAS_SKRETU_90_LEWO_MS   650U
#define CZAS_SKRETU_90_PRAWO_MS  650U
#define WYPELNIENIE_SKRETU       90

void naped_start (void) {
	HAL_StatusTypeDef status_ENA = HAL_TIM_PWM_Start(&htim1, TIM_CHANNEL_3);
	if (status_ENA!=HAL_OK){
		Error_Handler();
	}
	HAL_StatusTypeDef status_ENB = HAL_TIM_PWM_Start(&htim1, TIM_CHANNEL_4);
	if (status_ENB!=HAL_OK){
		Error_Handler();
	}
	stop();
}

static void silnik_A(direction_t kierunek, uint8_t velocity){
	if (kierunek == FORWARD){
		HAL_GPIO_WritePin(IN1_GPIO_Port, IN1_Pin, GPIO_PIN_SET);
		HAL_GPIO_WritePin(IN2_GPIO_Port, IN2_Pin, GPIO_PIN_RESET);
	}
	if (kierunek == BACKWARD){
		HAL_GPIO_WritePin(IN1_GPIO_Port, IN1_Pin, GPIO_PIN_RESET);
		HAL_GPIO_WritePin(IN2_GPIO_Port, IN2_Pin, GPIO_PIN_SET);
	}
	if (velocity >PREDKOSC_MAX){
		velocity=PREDKOSC_MAX;
	}
	uint16_t CCR_value = 50 * velocity; //ARR=4999
	__HAL_TIM_SET_COMPARE (&htim1, TIM_CHANNEL_3, CCR_value);
}
static void silnik_B(direction_t kierunek, uint8_t velocity){
	if (kierunek == FORWARD){
		HAL_GPIO_WritePin(IN3_GPIO_Port, IN3_Pin, GPIO_PIN_SET);
		HAL_GPIO_WritePin(IN4_GPIO_Port, IN4_Pin, GPIO_PIN_RESET);
	}
	if (kierunek == BACKWARD){
		HAL_GPIO_WritePin(IN3_GPIO_Port, IN3_Pin, GPIO_PIN_RESET);
		HAL_GPIO_WritePin(IN4_GPIO_Port, IN4_Pin, GPIO_PIN_SET);
	}
	if (velocity >PREDKOSC_MAX){
		velocity=PREDKOSC_MAX;
	}
	uint16_t CCR_value = 50 * velocity;
	__HAL_TIM_SET_COMPARE (&htim1, TIM_CHANNEL_4, CCR_value);
}
void forward (uint8_t wsp_wypelnienia){
	silnik_A (FORWARD, wsp_wypelnienia);
	silnik_B (FORWARD, wsp_wypelnienia);
}
void backward (uint8_t wsp_wypelnienia){
	silnik_A (BACKWARD, wsp_wypelnienia);
	silnik_B (BACKWARD, wsp_wypelnienia);
}
void left (uint8_t wsp_wypelnienia){
	silnik_A (BACKWARD, wsp_wypelnienia);
	silnik_B (FORWARD, wsp_wypelnienia);
}
void right (uint8_t wsp_wypelnienia){
	silnik_A (FORWARD, wsp_wypelnienia);
	silnik_B (BACKWARD, wsp_wypelnienia);
}
void stop(void){ //silniki toczą się swobodnie, bez hamowania
	__HAL_TIM_SET_COMPARE (&htim1, TIM_CHANNEL_3, 0);
	__HAL_TIM_SET_COMPARE (&htim1, TIM_CHANNEL_4, 0);
}
void brake (void){ //zatrzymanie kół
	uint16_t CCR_value = 50 * PREDKOSC_MAX; //szybciej wyhamuje
	__HAL_TIM_SET_COMPARE (&htim1, TIM_CHANNEL_3, CCR_value);
	__HAL_TIM_SET_COMPARE (&htim1, TIM_CHANNEL_4, CCR_value);
	HAL_GPIO_WritePin(IN1_GPIO_Port, IN1_Pin, GPIO_PIN_SET);
	HAL_GPIO_WritePin(IN2_GPIO_Port, IN2_Pin, GPIO_PIN_SET);
	HAL_GPIO_WritePin(IN3_GPIO_Port, IN3_Pin, GPIO_PIN_SET);
	HAL_GPIO_WritePin(IN4_GPIO_Port, IN4_Pin, GPIO_PIN_SET);
}

void turn_left_90(uint8_t wsp_wypelnienia, uint16_t czas_ms)
{
    uint32_t start_tick = HAL_GetTick();
    left(wsp_wypelnienia);
    while ((HAL_GetTick() - start_tick) < czas_ms)
    {
        // Opcjonalnie możesz tu dalej obsługiwać flagi DMA / czujnik, jeśli nie blokuje to pętli
    }
    brake(); // lub stop(), jeśli hamowanie daje zbyt gwałtowny odrzut
}

void turn_right_90(uint8_t wsp_wypelnienia, uint16_t czas_ms)
{
    uint32_t start_tick = HAL_GetTick();
    right(wsp_wypelnienia);
    while ((HAL_GetTick() - start_tick) < czas_ms)
    {
    }
    brake();
}

void turn_left(void)
{
    turn_left_90(WYPELNIENIE_SKRETU, CZAS_SKRETU_90_LEWO_MS);
}

void turn_right(void)
{
    turn_right_90(WYPELNIENIE_SKRETU, CZAS_SKRETU_90_PRAWO_MS);
}
