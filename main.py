#!/usr/bin/env python3
"""
Projeto OpenGL Avançado - Cenário Virtual
Terreno procedural + Cubos + Ciclo dia/noite + Câmera FPS

Controles:
    W/A/S/D - Movimentação
    Mouse   - Olhar ao redor
    Space   - Pular
    Shift   - Correr
    ESC     - Sair
"""

import pygame
from pygame.locals import *
from OpenGL.GL import *
from OpenGL.GLU import *
import numpy as np
import sys

# Importa nossos módulos
from utils import create_shader_program
from camera import Camera
from lighting import DayNightCycle
from terrain import Terrain
from models import Scene

def main():
    # Inicializa Pygame e OpenGL
    pygame.init()
    display = (1280, 720)
    pygame.display.set_mode(display, DOUBLEBUF | OPENGL)
    pygame.display.set_caption("Projeto Final - OpenGL Avançado")
    pygame.event.set_grab(True)
    pygame.mouse.set_visible(False)
    
    glEnable(GL_DEPTH_TEST)
    glEnable(GL_BLEND)
    glBlendFunc(GL_SRC_ALPHA, GL_ONE_MINUS_SRC_ALPHA)

    # 1. Carregar Shaders
    print("Compilando Shaders...")
    with open("shader.vert", "r") as f: v_code = f.read()
    with open("shader.frag", "r") as f: f_code = f.read()
    shader = create_shader_program(v_code, f_code)
    if not shader: sys.exit(1)
    glUseProgram(shader)

    # 2. Inicializar Câmera e Luz
    camera = Camera()
    day_night = DayNightCycle()

    # 3. Gerar Terreno
    print("Gerando Terreno...")
    terrain = Terrain(size=300)

    # 4. Carregar Personagens
    print("Carregando Modelos GLB...")
    scene = Scene()
    # CERTIFIQUE-SE QUE OS NOMES ESTÃO IGUAIS NA PASTA ASSETS
    model_files = [
        "assets/char1.glb", 
        "assets/char2.glb", 
        "assets/char3.glb", 
        "assets/char4.glb"
    ]
    scene.load(model_files)
    scene.generate_random_positions(count_per_model=20, terrain_size=300)

    # Loop Principal
    clock = pygame.time.Clock()
    running = True
    
    while running:
        dt = clock.tick(60) / 1000.0 # Segundos
        
        for event in pygame.event.get():
            if event.type == QUIT: running = False
            if event.type == KEYDOWN and event.key == K_ESCAPE: running = False
            if event.type == MOUSEMOTION:
                camera.process_mouse(event.rel[0], event.rel[1])
        
        camera.process_keyboard(pygame.key.get_pressed())
        camera.update_physics()
        day_night.update(dt)

        # Render
        sky = day_night.sky_color
        glClearColor(sky[0], sky[1], sky[2], 1.0)
        glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT)
        
        glUseProgram(shader)
        
        # Configurar Matrizes de Projeção e View
        glMatrixMode(GL_PROJECTION)
        glLoadIdentity()
        gluPerspective(45, (display[0]/display[1]), 0.1, 500.0)
        proj_matrix = glGetFloatv(GL_PROJECTION_MATRIX)
        
        view_matrix = camera.get_view_matrix()
        
        glUniformMatrix4fv(glGetUniformLocation(shader, "projection"), 1, GL_FALSE, proj_matrix)
        glUniformMatrix4fv(glGetUniformLocation(shader, "view"), 1, GL_FALSE, view_matrix)
        
        # Configurar Luz e Fog
        glUniform3fv(glGetUniformLocation(shader, "sunPos"), 1, day_night.sun_pos)
        glUniform3fv(glGetUniformLocation(shader, "sunColor"), 1, day_night.sun_color)
        glUniform3fv(glGetUniformLocation(shader, "skyColor"), 1, sky)
        glUniform3fv(glGetUniformLocation(shader, "viewPos"), 1, camera.position)
        glUniform1f(glGetUniformLocation(shader, "fogDensity"), 0.003) # Ajuste a neblina aqui

        # Desenhar Objetos
        terrain.render(shader)
        scene.render(shader)
        
        pygame.display.flip()
        
    pygame.quit()

if __name__ == "__main__":
    main()
