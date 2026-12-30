import tkinter as tk
from tkinter import ttk, messagebox
import sounddevice as sd
import numpy as np
import queue
import threading


class DTROLL:

    RATE = 48000
    BLOCK = 480

    def __init__(self, root):
        self.root = root
        self.root.title("DTROLL V2")
        self.root.geometry("470x700")
        self.root.configure(bg="#101014")
        self.root.resizable(False, False)

        self.running = False
        self.interference = False

        self.effect = "WHITE NOISE"
        self.intensity = 7500
        self.volume = 100
        self.effect_volume = 50

        self.audio_queue = queue.Queue(maxsize=40)
        self.lock = threading.Lock()

        self.input_stream = None
        self.output_stream = None

        self.phase = 0.0
        self.sweep_phase = 0.0

        self.horn_phase = 0.0

        self.inputs = []
        self.outputs = []

        self.create_ui()
        self.refresh_devices()

    # =========================
    # INTERFACE
    # =========================

    def create_ui(self):

        tk.Label(
            self.root,
            text="DTROLL",
            font=("Arial", 36, "bold"),
            fg="#ff3030",
            bg="#101014",
        ).pack(pady=(18, 0))

        tk.Label(
            self.root,
            text="V2 // AUDIO INTERFERENCE SYSTEM",
            fg="#777777",
            bg="#101014",
        ).pack(pady=(0, 20))

        self.device_label("MICROFONE FÍSICO")

        self.input_box = ttk.Combobox(self.root, state="readonly")
        self.input_box.pack(fill="x", padx=30, pady=5)

        self.device_label("MICROFONE VIRTUAL")

        self.output_box = ttk.Combobox(self.root, state="readonly")
        self.output_box.pack(fill="x", padx=30, pady=5)

        tk.Label(
            self.root,
            text="SELECIONE O EFEITO",
            fg="white",
            bg="#101014",
            font=("Arial", 10, "bold"),
        ).pack(pady=(20, 8))

        self.effect_box = ttk.Combobox(
            self.root,
            values=[
                "WHITE NOISE",
                "BIP BIP KKKKK",
                "RADIO CRUSH",
                "SPEAKER BLOWN",
                "TV STATIC",
                "ELECTRIC CRACKLE",
                "SUBMARINE RADIO",
                "BASS VIBRATION",
                "ALIEN TRANSMISSION",
                "GLITCH STORM",
                "UNDERWATER",
                "LASER VOICE",
                "BROKEN SPEAKER",
                "GHOST RADIO",
                "SPACE ENGINE",
                "DIGITAL ROBOT",
                "EARTHQUAKE",
                "CHAOS MIX",
                "MOTOR RUMBLE",
                "DEEP PULSE",
                "MECHANICAL BUZZ",
                "VIBRADOR REDUX",
                "BOTH",
                "BUZINA DE NAVIO 1",
                "BUZINA DE NAVIO 2",
                "BUZINA DE NAVIO 3",
                "BUZINA DE NAVIO 4",
                "BUZINA DE NAVIO 5",
                "BUZINA DE NAVIO 6",
                "BUZINA DE NAVIO 7",
                "BUZINA DE NAVIO 8",
                "BUZINA DE NAVIO 9",
            ],
            state="readonly",
        )
        self.effect_box.current(0)
        self.effect_box.pack(fill="x", padx=30)

        self.effect_box.bind("<<ComboboxSelected>>", self.select_effect)

        self.effect_button = tk.Button(
            self.root,
            text="INTERFERENCE: OFF",
            command=self.toggle_effect,
            bg="#292929",
            fg="white",
            font=("Arial", 11, "bold"),
            relief="flat",
            height=2,
        )
        self.effect_button.pack(fill="x", padx=30, pady=15)

        self.slider_label("INTENSIDADE GERAL")

        self.intensity_slider = tk.Scale(
            self.root,
            from_=0,
            to=90000,
            orient="horizontal",
            bg="#101014",
            fg="white",
            troughcolor="#ff2222",
            highlightthickness=0,
            command=self.change_intensity,
        )
        self.intensity_slider.set(7500)
        self.intensity_slider.pack(fill="x", padx=30)

        self.slider_label("VOLUME DA VOZ")

        self.volume_slider = tk.Scale(
            self.root,
            from_=0,
            to=200,
            orient="horizontal",
            bg="#101014",
            fg="white",
            troughcolor="#555555",
            highlightthickness=0,
            command=self.change_volume,
        )
        self.volume_slider.set(100)
        self.volume_slider.pack(fill="x", padx=30)

        self.slider_label("VOLUME DOS EFEITOS")

        self.effect_slider = tk.Scale(
            self.root,
            from_=0,
            to=100,
            orient="horizontal",
            bg="#101014",
            fg="white",
            troughcolor="#ff5555",
            highlightthickness=0,
            command=self.change_effect_volume,
        )
        self.effect_slider.set(50)
        self.effect_slider.pack(fill="x", padx=30)

        self.status = tk.Label(
            self.root,
            text="● DESCONECTADO",
            fg="#ff4444",
            bg="#101014",
            font=("Arial", 11, "bold"),
        )
        self.status.pack(pady=15)

        tk.Button(
            self.root,
            text="INICIAR DTROLL",
            command=self.start,
            bg="#cc2222",
            fg="white",
            font=("Arial", 12, "bold"),
            relief="flat",
            height=2,
        ).pack(fill="x", padx=30)

        tk.Button(
            self.root,
            text="PARAR",
            command=self.stop,
            bg="#292929",
            fg="white",
            relief="flat",
            height=2,
        ).pack(fill="x", padx=30, pady=7)

        tk.Button(
            self.root,
            text="ATUALIZAR DISPOSITIVOS",
            command=self.refresh_devices,
            bg="#202027",
            fg="white",
            relief="flat",
        ).pack(pady=5)

    def device_label(self, text):
        tk.Label(self.root, text=text, fg="white", bg="#101014").pack(pady=(8, 0))

    def slider_label(self, text):
        tk.Label(self.root, text=text, fg="#aaaaaa", bg="#101014").pack(pady=(10, 0))

    # =========================
    # DISPOSITIVOS
    # =========================

    def refresh_devices(self):

        devices = sd.query_devices()

        self.inputs = [
            (i, d["name"]) for i, d in enumerate(devices) if d["max_input_channels"] > 0
        ]

        self.outputs = [
            (i, d["name"])
            for i, d in enumerate(devices)
            if d["max_output_channels"] > 0
        ]

        self.input_box["values"] = [name for _, name in self.inputs]

        self.output_box["values"] = [name for _, name in self.outputs]

        if self.inputs:
            self.input_box.current(0)

        if self.outputs:
            cable = next(
                (
                    n
                    for n, (_, name) in enumerate(self.outputs)
                    if "cable input" in name.lower()
                ),
                0,
            )
            self.output_box.current(cable)

    # =========================
    # CONTROLES
    # =========================

    def select_effect(self, event=None):
        self.effect = self.effect_box.get()

    def toggle_effect(self):

        with self.lock:
            self.interference = not self.interference
            enabled = self.interference

        self.effect_button.config(
            text="INTERFERENCE: ON" if enabled else "INTERFERENCE: OFF",
            bg="#cc2222" if enabled else "#292929",
        )

    def change_intensity(self, value):
        with self.lock:
            self.intensity = float(value)

    def change_volume(self, value):
        with self.lock:
            self.volume = float(value) / 100

    def change_effect_volume(self, value):
        with self.lock:
            self.effect_volume = float(value) / 100

    # =========================
    # WHITE NOISE
    # =========================

    def white_noise(self, shape, amount):

        noise = np.random.normal(0, 1, shape).astype(np.float32)

        return noise * amount

    # =========================
    # BIP BIP KKKKK
    # =========================

    def amplifier_scream(self, frames, amount):

        # Oscilação aguda controlada
        frequency = 1800 + amount * 4500

        t = np.arange(frames, dtype=np.float32) / self.RATE

        phase = 2 * np.pi * frequency * t + self.phase

        tone = np.sin(phase)

        # Harmônicos para aparência de amplificador
        harmonic = np.sin(phase * 2.01) * 0.35 + np.sin(phase * 3.03) * 0.15

        self.phase = (phase[-1] + 2 * np.pi * frequency / self.RATE) % (2 * np.pi)

        # Ruído elétrico leve
        static = np.random.normal(0, 0.12, frames).astype(np.float32)

        signal = tone * 0.55 + harmonic + static

        return signal.reshape(-1, 1) * amount

    def radio_crush(self, audio, amount):
        # Textura granulada de rádio
        noise = np.random.normal(0, 0.12, audio.shape).astype(np.float32)

        crushed = np.round(audio * 18) / 18

        return crushed * 0.55 + noise * amount * 0.65

    def speaker_blown(self, audio, amount):
        # Saturação de alto-falante antigo
        drive = 1 + amount * 8

        saturated = np.tanh(audio * drive)

        return saturated * 0.7 + audio * 0.15

    def tv_static(self, audio, amount):
        # Estática granulada
        noise = np.random.uniform(-1, 1, audio.shape).astype(np.float32)

        return noise * amount * 0.55 + audio * 0.35

    def electric_crackle(self, audio, amount):
        # Estalos elétricos aleatórios
        crackle = np.zeros_like(audio)

        events = np.random.random(audio.shape) > (0.997 - amount * 0.02)

        spikes = np.random.choice([-1.0, 1.0], size=audio.shape)

        crackle[events] = spikes[events] * amount

        background = np.random.normal(0, amount * 0.10, audio.shape).astype(np.float32)

        return audio * 0.5 + crackle * 0.35 + background

    def submarine_radio(self, audio, amount):
        # Comunicação naval abafada e granulada
        muffled = np.tanh(audio * (1 + amount * 4))

        noise = np.random.normal(0, amount * 0.25, audio.shape).astype(np.float32)

        # Mistura de comunicação e estática
        return muffled * 0.65 + noise * 0.55

    def bass_vibration(self, frames, amount):
        t = np.arange(frames, dtype=np.float32) / self.RATE
        frequency = 65
        signal = np.sin(2 * np.pi * frequency * t)
        return (signal * amount * 0.25).reshape(-1, 1)

    def motor_rumble(self, frames, amount):
        t = np.arange(frames, dtype=np.float32) / self.RATE
        signal = (
            np.sin(2 * np.pi * 48 * t) * 0.5
            + np.sin(2 * np.pi * 96 * t) * 0.25
            + np.sin(2 * np.pi * 144 * t) * 0.15
        )
        return (signal * amount * 0.25).reshape(-1, 1)

    def deep_pulse(self, frames, amount):
        t = np.arange(frames, dtype=np.float32) / self.RATE
        pulse = (np.sin(2 * np.pi * 3 * t) + 1) / 2
        tone = np.sin(2 * np.pi * 55 * t)
        return (tone * pulse * amount * 0.25).reshape(-1, 1)

    def mechanical_buzz(self, frames, amount):
        t = np.arange(frames, dtype=np.float32) / self.RATE
        signal = (
            np.sin(2 * np.pi * 90 * t)
            + 0.35 * np.sin(2 * np.pi * 180 * t)
            + 0.15 * np.sin(2 * np.pi * 360 * t)
        )
        return (np.tanh(signal * 2) * amount * 0.2).reshape(-1, 1)

    def sub_bass_waves(self, frames, amount):
        t = np.arange(frames, dtype=np.float32) / self.RATE
        modulation = 0.5 + 0.5 * np.sin(2 * np.pi * 0.7 * t)
        bass = np.sin(2 * np.pi * 38 * t)
        return (bass * modulation * amount * 0.25).reshape(-1, 1)

    def alien_transmission(self, audio, amount):
        t = np.arange(len(audio), dtype=np.float32).reshape(-1, 1) / self.RATE
        mod = np.sin(2 * np.pi * 7 * t)
        return np.tanh(audio * (1 + amount * 4) * (1 + mod * amount * 0.5))

    def glitch_storm(self, audio, amount):
        result = audio.copy()
        mask = np.random.random(audio.shape) > (0.995 - amount * 0.015)
        result[mask] = np.random.uniform(-1, 1, np.count_nonzero(mask))
        return result

    def underwater(self, audio, amount):
        # Aproximação de som abafado por suavização
        alpha = 0.12 + amount * 0.18
        result = np.empty_like(audio)
        previous = 0.0

        for i in range(len(audio)):
            previous += alpha * (audio[i, 0] - previous)
            result[i, 0] = previous

        return result

    def laser_voice(self, audio, amount):
        t = np.arange(len(audio), dtype=np.float32).reshape(-1, 1) / self.RATE
        laser = np.sin(2 * np.pi * (500 + amount * 1000) * t)
        return np.tanh(audio * 2 + laser * amount * 0.2)

    def broken_speaker(self, audio, amount):
        drive = 1 + amount * 10
        crushed = np.tanh(audio * drive)
        return np.round(crushed * 12) / 12

    def ghost_radio(self, audio, amount):
        noise = np.random.normal(0, amount * 0.12, audio.shape).astype(np.float32)
        return audio * 0.55 + noise + np.tanh(audio * 2) * 0.25

    def space_engine(self, audio, amount):
        t = np.arange(len(audio), dtype=np.float32).reshape(-1, 1) / self.RATE
        engine = np.sin(2 * np.pi * (70 + 30 * np.sin(2 * np.pi * 2 * t)) * t)
        return audio * 0.5 + engine * amount * 0.18

    def digital_robot(self, audio, amount):
        levels = max(4, int(128 - amount * 120))
        return np.round(np.tanh(audio * 3) * levels) / levels

    def earthquake(self, audio, amount):
        t = np.arange(len(audio), dtype=np.float32).reshape(-1, 1) / self.RATE
        pulse = 0.5 + 0.5 * np.sin(2 * np.pi * 2 * t)
        bass = np.sin(2 * np.pi * 55 * t)
        return audio * 0.65 + bass * pulse * amount * 0.15

    def chaos_mix(self, audio, amount):
        noise = np.random.normal(0, 0.10 * amount, audio.shape).astype(np.float32)
        crushed = np.round(np.tanh(audio * 4) * 16) / 16
        return np.tanh(crushed * 0.7 + noise + audio * 0.5)

        # =========================
    # BUZINAS DE NAVIO
    # =========================

    def ship_horn(self, frames, amount, variant):

        frequencies = {
            1: 55,
            2: 62,
            3: 69,
            4: 78,
            5: 87,
            6: 98,
            7: 110,
            8: 123,
            9: 138,
        }

        frequency = frequencies[variant]

        t = np.arange(frames, dtype=np.float32) / self.RATE

        phase = 2 * np.pi * frequency * t + self.horn_phase

        # Tom principal grave
        fundamental = np.sin(phase)

        # Harmônicos para dar corpo à buzina
        harmonic1 = np.sin(phase * 2) * 0.55
        harmonic2 = np.sin(phase * 3) * 0.30
        harmonic3 = np.sin(phase * 4) * 0.15

        # Segunda frequência para dar profundidade
        secondary = np.sin(phase * 1.5) * 0.25

        # Pequena vibração marítima
        modulation = 0.85 + 0.15 * np.sin(
            2 * np.pi * 2 * t
        )

        signal = (
            fundamental * 0.65
            + harmonic1
            + harmonic2
            + harmonic3
            + secondary
        )

        signal *= modulation

        self.horn_phase = (
            phase[-1] + 2 * np.pi * frequency / self.RATE
        ) % (2 * np.pi)

        return (
            np.tanh(signal * 1.5) * amount * 0.75
        ).reshape(-1, 1)

    # =========================
    # PROCESSAMENTO
    # =========================

    def process_audio(self, audio):

        audio = audio.astype(np.float32).copy()

        with self.lock:
            enabled = self.interference
            amount = np.clip(self.intensity / 10000, 0, 1)
            voice_volume = self.volume
            effect_volume = self.effect_volume
            selected = self.effect

        if not enabled:
            return np.clip(audio * voice_volume, -1, 1)

        effect = np.zeros_like(audio)

        if selected == "WHITE NOISE":
            effect = self.white_noise(audio.shape, amount * effect_volume * 0.65)

        elif selected == "BIP BIP KKKKK":
            effect = self.amplifier_scream(len(audio), amount * effect_volume * 0.40)

        elif selected == "RADIO CRUSH":
            effect = self.radio_crush(audio, amount)

        elif selected == "SPEAKER BLOWN":
            effect = self.speaker_blown(audio, amount)

        elif selected == "TV STATIC":
            effect = self.tv_static(audio, amount)

        elif selected == "ELECTRIC CRACKLE":
            effect = self.electric_crackle(audio, amount)

        elif selected == "SUBMARINE RADIO":
            effect = self.submarine_radio(audio, amount)

        elif selected == "BOTH":
            effect = self.white_noise(
                audio.shape, amount * effect_volume * 0.5
            ) + self.amplifier_scream(len(audio), amount * effect_volume * 0.3)

        elif selected == "BASS VIBRATION":
            effect = self.bass_vibration(len(audio), amount)

        elif selected == "MOTOR RUMBLE":
            effect = self.motor_rumble(len(audio), amount)

        elif selected == "DEEP PULSE":
            effect = self.deep_pulse(len(audio), amount)

        elif selected == "MECHANICAL BUZZ":
            effect = self.mechanical_buzz(len(audio), amount)

        elif selected == "VIBRADOR REDUX":
            effect = self.sub_bass_waves(len(audio), amount)

            

        elif selected == "BUZINA DE NAVIO 1":
            effect = self.ship_horn(len(audio), amount, 1)

        elif selected == "BUZINA DE NAVIO 2":
            effect = self.ship_horn(len(audio), amount, 2)

        elif selected == "BUZINA DE NAVIO 3":
            effect = self.ship_horn(len(audio), amount, 3)

        elif selected == "BUZINA DE NAVIO 4":
            effect = self.ship_horn(len(audio), amount, 4)

        elif selected == "BUZINA DE NAVIO 5":
            effect = self.ship_horn(len(audio), amount, 5)

        elif selected == "BUZINA DE NAVIO 6":
            effect = self.ship_horn(len(audio), amount, 6)

        elif selected == "BUZINA DE NAVIO 7":
            effect = self.ship_horn(len(audio), amount, 7)

        elif selected == "BUZINA DE NAVIO 8":
            effect = self.ship_horn(len(audio), amount, 8)

        elif selected == "BUZINA DE NAVIO 9":
            effect = self.ship_horn(len(audio), amount, 9)

        result = audio * voice_volume * 0.7 + effect * effect_volume

        return np.clip(np.nan_to_num(result), -1, 1)

    # =========================
    # CAPTURA
    # =========================

    def capture_callback(self, indata, frames, time, status):
        if not self.running:
            return
        try:
            self.audio_queue.put_nowait(indata.copy())

        except queue.Full:
            try:
                self.audio_queue.get_nowait()
                self.audio_queue.put_nowait(indata.copy())
            except queue.Empty:
                pass

    # =========================
    # SAÍDA VIRTUAL
    # =========================

    def playback_callback(self, outdata, frames, time, status):
        outdata.fill(0)

        try:
            audio = self.audio_queue.get_nowait()
        except queue.Empty:
            return

        result = self.process_audio(audio)
        count = min(len(result), frames)
        outdata[:count] = result[:count]

    # =========================
    # INICIAR
    # =========================

    def start(self):
        if self.running:
            return

        if self.input_box.current() < 0 or self.output_box.current() < 0:
            messagebox.showerror("DTROLL", "Selecione os dispositivos de áudio.")
            return

        input_id = self.inputs[self.input_box.current()][0]
        output_id = self.outputs[self.output_box.current()][0]
        self.audio_queue = queue.Queue(maxsize=40)

        try:
            self.input_stream = sd.InputStream(
                device=input_id,
                samplerate=self.RATE,
                channels=1,
                dtype="float32",
                blocksize=self.BLOCK,
                callback=self.capture_callback,
            )

            self.output_stream = sd.OutputStream(
                device=output_id,
                samplerate=self.RATE,
                channels=1,
                dtype="float32",
                blocksize=self.BLOCK,
                callback=self.playback_callback,
            )

            self.output_stream.start()
            self.running = True
            self.input_stream.start()
            self.status.config(text="● DTROLL TRANSMITINDO", fg="#33ff77")

        except Exception as e:
            self.stop()
            messagebox.showerror("Erro DTROLL", str(e))

    # =========================
    # PARAR
    # =========================

    def stop(self):
        self.running = False

        for stream in (self.input_stream, self.output_stream):
            if stream:
                try:
                    stream.stop()
                    stream.close()
                except Exception:
                    pass

        self.input_stream = None
        self.output_stream = None
        self.status.config(text="● DESCONECTADO", fg="#ff4444")

    def close(self):
        self.stop()
        self.root.destroy()


if __name__ == "__main__":
    
    root = tk.Tk()
    app = DTROLL(root)
    root.protocol("WM_DELETE_WINDOW", app.close)
    root.mainloop()
