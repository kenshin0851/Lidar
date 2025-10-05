# -*- coding: utf-8 -*-
"""
Created on Sun Oct  5 17:52:07 2025

@author: kimke
"""

import serial
import time

# Arduino 코드의 `buff` 배열과 동일한 바이트 시퀀스
# 센서에 거리 측정을 요청하는 명령입니다.
command = bytes([0x80, 0x06, 0x03, 0x77])

# 시리얼 포트 설정
# 사용자의 환경에 맞게 포트 이름을 변경해야 합니다.
# - Windows: 'COM3', 'COM4' 등
# - Linux: '/dev/ttyUSB0', '/dev/ttyACM0' 등
# - macOS: '/dev/cu.usbserial-XXXX' 등
# Arduino 코드의 mySerial.begin(9600)에 해당합니다.
SERIAL_PORT = 'COM3'  # <-- 사용자의 시리얼 포트 이름으로 변경하세요!
BAUD_RATE = 9600

try:
    # 시리얼 포트 열기
    ser = serial.Serial(SERIAL_PORT, BAUD_RATE, timeout=1)
    print(f"'{SERIAL_PORT}' 포트가 성공적으로 열렸습니다.")

    # Arduino의 loop() 함수와 같은 역할을 하는 무한 루프
    while True:
        try:
            # 1. 센서에 측정 명령 보내기
            # Arduino의 mySerial.print(buff)에 해당합니다.
            ser.write(command)
            
            # 센서가 응답을 준비할 시간을 약간 줍니다.
            time.sleep(0.1)

            # 2. 센서로부터 응답 데이터 읽기
            # 응답 데이터는 총 11바이트이므로, 11바이트가 수신될 때까지 기다립니다.
            if ser.in_waiting >= 11:
                # Arduino의 for문으로 11번 mySerial.read()를 호출하는 것과 같습니다.
                data = ser.read(11)

                # 3. 체크섬(Checksum) 계산 및 검증
                # Arduino 코드의 체크섬 계산 로직과 동일합니다.
                # 받은 데이터의 첫 10바이트를 모두 더합니다.
                checksum = sum(data[:10])
                
                # 2의 보수(Two's complement)를 계산합니다.
                # 8비트(unsigned char) 기준으로 계산하기 위해 & 0xFF 마스킹을 사용합니다.
                calculated_checksum = (~checksum & 0xFF) + 1

                # 수신된 11번째 바이트(data[10])와 계산된 체크섬을 비교합니다.
                if data[10] == calculated_checksum:
                    # 4. 데이터 파싱(Parsing)
                    # 에러 메시지('ERR')인지 확인합니다.
                    # b'ERR'은 바이트 문자열을 의미합니다.
                    if data[3:6] == b'ERR':
                        print("측정 범위를 벗어났습니다. (Out of range)")
                    else:
                        # 정상 데이터인 경우, 거리를 계산합니다.
                        # Arduino 코드의 계산식을 Python 방식으로 변환한 것입니다.
                        # data[3]~data[9]는 ASCII 코드 값이므로, 이를 문자열로 변환 후 숫자로 바꿉니다.
                        try:
                            # 예: data[3:6]가 b'123'이고 data[7:10]가 b'456'일 때
                            # '123.456' 형태의 문자열을 만듭니다.
                            distance_str = f"{data[3:6].decode('ascii')}.{data[7:10].decode('ascii')}"
                            distance = float(distance_str)
                            
                            # 계산된 거리를 소수점 3자리까지 출력합니다.
                            print(f"거리 = {distance:.3f} M")

                        except (UnicodeDecodeError, ValueError) as e:
                            print(f"데이터 파싱 오류: {e}")
                else:
                    print("잘못된 데이터입니다! (Invalid Data!)")
            
            # 다음 측정을 위해 잠시 대기합니다. (1초마다 측정)
            time.sleep(0.1)

        except KeyboardInterrupt:
            # Ctrl+C를 누르면 루프를 종료합니다.
            print("프로그램을 종료합니다.")
            break

except serial.SerialException as e:
    print(f"시리얼 포트를 열 수 없습니다: {e}")

finally:
    # 프로그램 종료 시 시리얼 포트를 안전하게 닫습니다.
    if 'ser' in locals() and ser.is_open:
        ser.close()
        print("시리얼 포트가 닫혔습니다.")