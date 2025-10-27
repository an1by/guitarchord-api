# Альтернатива: обнаружение высоты тона (питча) с выбором аудиовхода
import aubio
import pyaudio
import numpy as np

# Создаем объект PyAudio
p = pyaudio.PyAudio()

def decode_device_name(device_name):
    return device_name.encode('windows-1251').decode('utf8')


# Получаем список доступных аудиоустройств
print("Доступные аудиоустройства:")
print("-" * 50)
for i in range(p.get_device_count()):
    device_info = p.get_device_info_by_index(i)
    if device_info['maxInputChannels'] > 0:  # Только входные устройства
        device_name = decode_device_name(device_info['name'])
        print(f"{i}: {device_name} (каналов: {device_info['maxInputChannels']})")

print("-" * 50)

# Выбор устройства
try:
    device_index = int(input("Выберите номер аудиоустройства: "))

    # Проверяем, что устройство существует и поддерживает вход
    device_info = p.get_device_info_by_index(device_index)
    if device_info['maxInputChannels'] == 0:
        print("Ошибка: выбранное устройство не поддерживает вход!")
        exit()

    print(f"Выбрано устройство: {device_info['name']}")

except (ValueError, IndexError):
    print("Неверный выбор, используется устройство по умолчанию")
    device_index = None

# Настройки аудиопотока
format = pyaudio.paFloat32
channels = 1
rate = 44100
frames_per_buffer = 1024

# Создаем аудиопоток с выбранным устройством
stream = p.open(format=format,
                channels=channels,
                rate=rate,
                input=True,
                input_device_index=device_index,
                frames_per_buffer=frames_per_buffer)

# Pitch detection вместо chords
pitch_detector = aubio.pitch("default", 2048, 1024, 44100)
pitch_detector.set_unit("midi")
pitch_detector.set_tolerance(0.8)

print("\nОпределяю ноты... (Нажмите Ctrl+C для остановки)")
print("-" * 50)

try:
    while True:
        data = stream.read(1024, exception_on_overflow=False)
        samples = np.frombuffer(data, dtype=np.float32)
        pitch = pitch_detector(samples)[0]

        if pitch > 0:
            # Конвертируем MIDI номер в название ноты
            note_names = ['C', 'C#', 'D', 'D#', 'E', 'F', 'F#', 'G', 'G#', 'A', 'A#', 'B']
            note_number = int(round(pitch))
            octave = note_number // 12 - 1
            note_name = note_names[note_number % 12]
            full_note = f"{note_name}{octave}"

            print(f"🎵 Нота: {full_note} ({pitch:.1f})")

except KeyboardInterrupt:
    print("\nОстановка...")

finally:
    # Корректное закрытие ресурсов
    stream.stop_stream()
    stream.close()
    p.terminate()
    print("Аудиопоток закрыт")
