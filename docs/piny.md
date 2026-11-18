# Mapa pinów – VoiceBot (STM32L476G-DISCO)

## 1. Piny zajęte wewnątrz płytki (nie wychodzą na P1/P2)

| Sygnał | Pin | Peryferium | Uwagi |
|---|---|---|---|
| Mikrofon – zegar | PE9 | DFSDM1_CKOUT (AF6) | mikrofon MP34DT01 |
| Mikrofon – dane | PE7 | DFSDM1_DATIN2 (AF6) | |
| Wirtualny port COM – TX | PD5 | USART2_TX | do ST-LINK przez SB13 i SB16 (zamknięte) |
| Wirtualny port COM – RX | PD6 | USART2_RX | |
| LD4 (czerwona), opcjonalnie | PB2 | GPIO_Output | wyprowadzona też na P1-8 |
| LD5 (zielona), opcjonalnie | PE8 | GPIO_Output | wyprowadzona też na P1-9 |

## 2. Napęd (L298N) i czujnik odległości (HC-SR04)

| Sygnał | Pin MCU | Złącze | Peryferium i tryb | Uwagi |
|---|---|---|---|---|
| ENA (prędkość silnika lewego) | PE13 | P2-16 | TIM1_CH3 (AF1), PWM Generation | zdjąć zworkę na module L298N, inaczej PWM nic nie robi |
| ENB (prędkość silnika prawego) | PE14 | P2-17 | TIM1_CH4 (AF1), PWM Generation | zdjąć zworkę na module L298N, inaczej PWM nic nie robi; oba kanały na jednym timerze = ta sama częstotliwość |
| IN1 | PE12 | P2-15 | GPIO_Output | silnik lewy |
| IN2 | PE10 | P2-14 | GPIO_Output | silnik lewy |
| IN3 | PE15 | P2-18 | GPIO_Output | silnik prawy |
| IN4 | PH0 | P2-9 | GPIO_Output | silnik prawy; wymaga wyłączonego HSE |
| HC-SR04 Trigger | PD0 | P1-17 | GPIO_Output | impuls min. 10 µs |
| HC-SR04 Echo | PB3 | P1-7 | TIM2_CH2 (AF1), Input Capture | przez dzielnik 1 kΩ / 2 kΩ |

Zasilanie i masa:

| Co | Gdzie | Uwagi |
|---|---|---|
| Zasilanie płytki na robocie | P2-3 (`5V_I`) | 5 V z przetwornicy zasilanej z koszyka 2×18650; zasilacz zgodny z SELV (UM1879). Zworka JP2 niepotrzebna (dotyczy tylko ładowarki USB na CN1) |
| 5 V dla HC-SR04 | wyjście 5 V przetwornicy (ta sama linia co P2-3) albo P2-5 (`5V`) | P2-5 to wyjście 5 V płytki dla układów dodatkowych (poza trybem bateryjnym z CR2032; zmierzyć na nim 5 V przed podłączeniem czujnika)|
| Masa (GND) | P1-2, P1-4, P1-19, P1-20, P2-2, P2-6, P2-12, P2-19, P2-20 | masy L298N, czujnika i płytki muszą być połączone |

## 3. Piny na złączach, które nie będą używane i powód

| Pin | Złącze | Powód |
|---|---|---|
| PA0, PA1, PA2, PA3, PA5 | P1-10…14 | joystick; na schemacie w jego bloku są kondensatory 100 nF (C41–C44, C46), które zniekształciłyby PWM i impuls Echo |
| PB6, PB7 | P1-15, P1-16 | magistrala I2C1 (układ audio  na płytce, złącze CN2); wolne na przyszłość |
| PE11 | P2-13 | QSPI_NCS; rezystor R74 (10 kΩ) do 3V trzyma CS w stanie wysokim, więc przy nieruszonym pinie pamięć jest nieaktywna |
| PC14, PC15 | P2-7, P2-8 | kwarc 32,768 kHz (SB19, SB20) |
| PB2, PE8 | P1-8, P1-9 | diody LD4 i LD5 (opcjonalnie w projekcie) |
| PH1 | P2-10 | wolny, zapas |

Piny PE10, PE12–PE15 są liniami pamięci QSPI Flash (AF10), ale ta pamięć nie jest używana w projekcie (model idzie do Flash mikrokontrolera przez X-CUBE-AI), więc można je wykorzystać jako zwykłe piny. (Póki CS (PE11) jest wysoko, pamięć ignoruje stan tych linii.)

Piny z dodatkowym połączeniem na płytce, które wybraliśmy mimo to, bo nie przeszkadzają:

- **PD0** (P1-17) jest też linią `EXT_RST` złącza CN2 (pin 4). Nic nie podłączamy do CN2.
- **PH0** (P2-9) jest przez SB21 i SB22 połączony z niezamontowanym kwarcem X2 (domyślnie zamknięte, nie przeszkadza). SB18 (MCO z ST-LINK do PH0) musi zostać otwarte (i domyślnie jest).
- **PB3** (P1-7) to linia SWO, przez SB14 połączona z ST-LINK (jego PA10, wejście odbiorcze SWO). (Echo w niczym nie przeszkadza, ale w CubeMX trzeba będzie wyłączyć SWO.)

Pinów LCD (COM0–COM3: PA8, PA9, PA10, PB9; segmenty na portach A, B, C, D) nie używamy do niczego innego, więc opcjonalny wyświetlacz nie koliduje z mapą.


## 4. Ustawienia CubeMX wynikające z mapy

- SYS → Debug: **Serial Wire** (Trace Asynchronous SW zajmuje PB3, czyli Echo).
- RCC → HSE: **Disable** (PH0 ma być zwykłym GPIO).
- Zegar: PLL z HSI16, SYSCLK 80 MHz, preskalery APB1 i APB2 = 1 (zegary timerów 80 MHz, jak w założeniach).