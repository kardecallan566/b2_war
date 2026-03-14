
import numpy as np
import pygame

# Constants
SAMPLE_RATE = 44100  # Samples per second
DURATION_SHOOT = 0.1 # seconds
DURATION_EXPLOSION = 0.4 # seconds
DURATION_POWERUP = 0.3 # seconds
DURATION_COIN = 0.15 # seconds

def generate_sound_array(freq, duration, decay_rate=3.0, wave_type='sine'):
    """Generates a numpy array for a sound with a decay."""
    t = np.linspace(0, duration, int(SAMPLE_RATE * duration), False)
    
    if wave_type == 'sine':
        audio = np.sin(freq * t * 2 * np.pi)
    elif wave_type == 'square':
        audio = np.sign(np.sin(freq * t * 2 * np.pi))
    elif wave_type == 'noise':
        audio = np.random.uniform(-1, 1, len(t))
    else:
        raise ValueError("Unsupported wave type")

    # Apply a decay envelope
    decay = np.exp(-decay_rate * t)
    audio *= decay
    
    # Avoid division by zero if audio is silent
    if np.max(np.abs(audio)) > 0:
        audio_normalized = audio * 32767 / np.max(np.abs(audio))
    else:
        audio_normalized = audio
    return audio_normalized.astype(np.int16)

def create_sound_from_array(arr):
    """Converts a numpy array into a playable pygame.Sound."""
    # Pygame needs a 2D array for stereo sound, so we stack our array
    stereo_arr = np.array([arr, arr]).T
    return pygame.sndarray.make_sound(stereo_arr)

# --- Sound Generation Functions ---

def generate_shoot_sound():
    """Generates a short, high-pitched 'pew' sound."""
    sound_arr = generate_sound_array(freq=880.0, duration=DURATION_SHOOT, decay_rate=5.0, wave_type='square')
    return create_sound_from_array(sound_arr)

def generate_explosion_sound():
    """Generates a noisy explosion sound."""
    sound_arr = generate_sound_array(freq=100.0, duration=DURATION_EXPLOSION, decay_rate=6.0, wave_type='noise')
    return create_sound_from_array(sound_arr)

def generate_powerup_sound():
    """Generates a rising tone for collecting a power-up."""
    part1 = generate_sound_array(freq=523.25, duration=DURATION_POWERUP/2, decay_rate=2.0, wave_type='sine') # C5
    part2 = generate_sound_array(freq=659.25, duration=DURATION_POWERUP/2, decay_rate=2.0, wave_type='sine') # E5
    sound_arr = np.concatenate((part1, part2))
    return create_sound_from_array(sound_arr)

def generate_coin_sound():
    """Generates a bright, quick 'clink' sound for collecting a coin."""
    sound_arr = generate_sound_array(freq=1300.0, duration=DURATION_COIN, decay_rate=9.0, wave_type='sine')
    return create_sound_from_array(sound_arr)
