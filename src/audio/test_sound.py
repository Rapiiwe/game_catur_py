"""
Script untuk test sound effects
Jalankan: python test_sound.py
"""

import pygame
import sys
import os

# Add src to path
sys.path.insert(0, os.path.dirname(__file__))

from src.audio.sound_manager import SoundManager
from src.config.settings import Settings

def main():
    pygame.init()
    settings = Settings()
    
    print("=" * 50)
    print("SOUND EFFECTS TESTER")
    print("=" * 50)
    
    # Initialize sound manager
    sound_manager = SoundManager(settings.ASSETS_DIR, enabled=True)
    
    # Check available sounds
    available = sound_manager.get_available_sounds()
    
    print(f"\nSound files found: {len(available)}/12")
    print("\nAvailable sounds:")
    for sound in available:
        print(f"  ✓ {sound}")
    
    # Check missing sounds
    all_sounds = [
        'move', 'capture', 'check', 'checkmate', 'castle', 'promote',
        'button_click', 'button_hover', 'game_start', 'game_end',
        'illegal', 'timer_low'
    ]
    
    missing = [s for s in all_sounds if s not in available]
    if missing:
        print("\nMissing sounds:")
        for sound in missing:
            print(f"  ✗ {sound}")
    
    print("\n" + "=" * 50)
    
    if not available:
        print("\nTidak ada sound effects yang ditemukan.")
        print("Lihat SOUND_GUIDE.md untuk panduan download sound.")
        print("\nGame akan tetap berjalan normal tanpa sound.")
        return
    
    print("\nTest sound effects:")
    print("Tekan nomor untuk play sound, 'q' untuk quit\n")
    
    test_sounds = [
        ('1', 'move', 'Move'),
        ('2', 'capture', 'Capture'),
        ('3', 'check', 'Check'),
        ('4', 'checkmate', 'Checkmate'),
        ('5', 'castle', 'Castle'),
        ('6', 'promote', 'Promote'),
        ('7', 'button_click', 'Button Click'),
        ('8', 'button_hover', 'Button Hover'),
        ('9', 'game_start', 'Game Start'),
        ('0', 'game_end', 'Game End'),
    ]
    
    for key, sound_name, label in test_sounds:
        status = "✓" if sound_name in available else "✗"
        print(f"  {key}. {status} {label}")
    
    print("\n  q. Quit")
    print()
    
    # Simple event loop for testing
    running = True
    while running:
        try:
            choice = input("Pilih sound (1-0, q): ").strip().lower()
            
            if choice == 'q':
                running = False
            elif choice in ['1', '2', '3', '4', '5', '6', '7', '8', '9', '0']:
                sound_map = {
                    '1': 'move', '2': 'capture', '3': 'check',
                    '4': 'checkmate', '5': 'castle', '6': 'promote',
                    '7': 'button_click', '8': 'button_hover',
                    '9': 'game_start', '0': 'game_end'
                }
                sound_name = sound_map[choice]
                if sound_name in available:
                    print(f"Playing: {sound_name}...")
                    sound_manager.play(sound_name)
                    pygame.time.wait(1000)  # Wait 1 second
                else:
                    print(f"Sound '{sound_name}' not available.")
            else:
                print("Invalid choice.")
        except KeyboardInterrupt:
            running = False
        except EOFError:
            running = False
    
    print("\nBye!")
    pygame.quit()

if __name__ == "__main__":
    main()
