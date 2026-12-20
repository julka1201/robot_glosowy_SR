# Mapa pinów – VoiceBot (STM32L476G-DISCO)

## 1. Piny narzucone przez płytkę

| Sygnał | Pin | Peryferium | Uwagi |
|---|---|---|---|
| Mikrofon MP34DT01 – zegar | PE9 | DFSDM1_CKOUT | Port AUDIO_CLK mikrofonu to pin PE9 (User Manual) i AF dla PE9 to m.in. DFSDM1_CKOUT (Datasheet). |
| Mikrofon – dane | PE7 | DFSDM1_DATIN2 | Port AUDIO_DIN mikrofonu to pin E7 (User Manual) i AF dla PE7 to m.in. DFSDM1_DATIN2 (Datasheet).|
| Wirtualny port COM – TX | PD5 | USART2_TX | Ze schematu w User Manual - pin PD5 podłączony do portu USART_TX. |
| Wirtualny port COM – RX | PD6 | USART2_RX | Ze schematu w User Manual - pin PD6 podłączony do portu USART_RX. |
| LD4 (czerwona), opcjonalnie | PB2 | GPIO_Output | User Manual: "the red LED is a user LED connected to the I/O PB2" |
| LD5 (zielona), opcjonalnie | PE8 | GPIO_Output | User Manual: "the green LED is a user LED connected to the I/O PE8" |

## 2. Napęd (L298N), czujnik odległości (HC-SR04) i serwo

| Sygnał | Pin MCU | Złącze | Peryferium i tryb | Uwagi |
|---|---|---|---|---|
| ENA (prędkość silnika lewego) | PE13 | P2-16 | TIM1_CH3, PWM Generation | zdjąć zworkę ENA na module L298N, inaczej PWM nie zadziała! |
| ENB (prędkość silnika prawego) | PE14 | P2-17 | TIM1_CH4, PWM Generation | zdjąć zworkę ENB na module L298N, inaczej PWM nie zadziała!; oba kanały na jednym timerze = ten sam okres i preskaler (ARR i PSC) |
| IN1 | PE10 | P2-14 | GPIO_Output | silnik lewy |
| IN2 | PE12 | P2-15 | GPIO_Output | silnik lewy |
| IN3 | PE15 | P2-18 | GPIO_Output | silnik prawy |
| IN4 | PD0 | P1-17 | GPIO_Output | silnik prawy; brak zewnętrznego modułu na CN2, więc linia EXT_RST, do której ten pin jest podłączony jest NC. |
| HC-SR04 Trigger | PH0 | P2-9 | GPIO_Output | impuls min. 10 µs; pin podłączony do kwarcu X2, który, zgodnie ze schematem w User Manual jest niewlutowany ("Not Fitted"), poza tym oba zewnętrzne oscylatory - HSE (piny PH0 i PH1) oraz LSE (piny PC14 i PC15) będą wyłączone |
| HC-SR04 Echo | PB3 | P1-7 | TIM2_CH2, Input Capture | Pin podciągnięty rezystorem 4,7 kΩ (R33) do 3,3 V ze stabilizatora płytki 3V3_REG (User Manual). Wyjście Echo czujnika (poziom równy napięciu zasilania czujnika, 4,5–5,5 V) jest podłączone do wejścia PB3 przez dzielnik: R1 = 1 kΩ szeregowo, R2 = 2 kΩ od węzła (PB3) do masy. Założenie o oknie 4,5–5,5 V wynika z tego, że pin PB3 jest FT (zgodnie z Datasheetem bezpieczny max. to 5,5 V dla pinów FT) i z zakresu napięć zasilania czujnika HC-SR04. |
| Serwo (obrót czujnika HC-SR04) – sygnał sterujący | PB6 | P1-15 | TIM4_CH1, PWM Generation | Osobny timer niż silniki, bo serwo wymaga innego okresu. PB6 jest też linią SCL magistrali I2C1 (kodek audio CS43L22 i złącze CN2; na schemacie przy liniach I2C1 są rezystory 10 kΩ do 3V), ale kodek nie jest używany, a PB7 (SDA) zostaje nieużywany. |

PE11 to pin QSPI_CS. Ustawić go na High, by zmiany sygnałów na pinach danych QSPI nie spowodowały przesyłu danych. NIC DO NIEGO NIE PODŁĄCZAĆ.

Zasilanie i masa:

| Co | Gdzie | Uwagi |
|---|---|---|
| Zasilanie płytki | P2-3 (`5V_I`) | 4 ogniwa AAA w szeregu (2 koszyki po 2 ogniwa, połączone szeregowo). Napięcie łączne musi mieścić się w 4,5–5,5 V; (zmierzyć multimetrem przed podłączeniem!) |
| 5 V dla HC-SR04 | ta sama szyna co P2-3 (równolegle) | Poziom Echo jest równy napięciu zasilania czujnika, więc to napięcie szyny (4,5–5,5 V) trafia na dzielnik przy PB3. |
| Zasilanie serwa | ta sama szyna co P2-3 i HC-SR04 (równolegle) | Serwo (np. SG90) pracuje w zakresie ok. 4,8–6 V. W ruchu pobiera znacznie większy prąd niż płytka i czujnik, więc podczas ruchu serwa zmierzyć multimetrem napięcie na P2-3 (musi pozostać w zakresie 4,5–5,5 V)! |
| Zasilanie silników (mostek H L298N) | zacisk VS modułu L298N | Osobny koszyk z 2 ogniwami 18650 w szeregu: ok. 7,4 V nominalnie (od ok. 6 V rozładowane do 8,4 V naładowane). Poniżej 12 V, więc zworka 5V-EN na module zostaje. |
| Masa (GND) | P2-2 - pin GND płytki i piny GND modułów | Jedna wspólna masa: minus koszyka płytki, minus koszyka silników, GND modułu L298N, czujnika, serwa i płytki. |

Zworki na module L298N: ENA i ENB zdjąć (inaczej PWM nie działa- łączą one ENA i ENB na stałe z +5 V modułu), 5V-EN zostawić.