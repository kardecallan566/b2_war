
import pygame

class SFXManager:
    def __init__(self):
        pygame.mixer.init()
        self.sounds = {}
        self.music = {}

    def load_sound(self, name, path):
        self.sounds[name] = pygame.mixer.Sound(path)
        
    def add_sound(self, name, sound_object):
        """Adds a pre-made pygame.Sound object to the manager."""
        self.sounds[name] = sound_object

    def play_sound(self, name):
        if name in self.sounds:
            self.sounds[name].play()

    def load_music(self, name, path):
        self.music[name] = path

    def play_music(self, name, loops=-1):
        if name in self.music:
            pygame.mixer.music.load(self.music[name])
            pygame.mixer.music.play(loops)

    def stop_music(self):
        pygame.mixer.music.stop()
