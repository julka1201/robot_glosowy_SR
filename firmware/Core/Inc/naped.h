/*
 * naped.h
 *
 *  Created on: Nov 29, 2026
 *      Author: julka
 */

#ifndef INC_NAPED_H_
#define INC_NAPED_H_
#include <stdint.h>
void forward (uint8_t wsp_wypelnienia);
void backward (uint8_t wsp_wypelnienia);
void left (uint8_t wsp_wypelnienia);
void right (uint8_t wsp_wypelnienia);
void stop (void);
void brake (void);
void naped_start (void); // uruchamia PWM na TIM1
#endif /* INC_NAPED_H_ */
