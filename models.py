"""
Models - Sistema para renderizar modelos (cubos como placeholder)
"""
import numpy as np
from OpenGL.GL import *
import random

from glb_utils import load_glb_model_with_texture

class GLBInstance:
    def __init__(self, filename):
        print(f"Carregando modelo: {filename}...")
      
        self.meshes = load_glb_model_with_texture(filename)
        self.vaos = []
        self.textures = []
        self.counts = []
        
        self.setup_opengl()
        
    def setup_opengl(self):
        for mesh in self.meshes:
            # Desempacota retorno do glb_utils
            verts, norms, uvs, indices, _, tex_img = mesh
            
            # 1. Configurar Textura
            tex_id = 0
            if tex_img:
                tex_id = glGenTextures(1)
                glBindTexture(GL_TEXTURE_2D, tex_id)
                img_data = tex_img.tobytes("raw", "RGBA", 0, -1)
                glTexImage2D(GL_TEXTURE_2D, 0, GL_RGBA, tex_img.width, tex_img.height, 0, GL_RGBA, GL_UNSIGNED_BYTE, img_data)
                glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MIN_FILTER, GL_LINEAR)
                glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MAG_FILTER, GL_LINEAR)
            self.textures.append(tex_id)
            
            # 2. Configurar VAO/VBOs
            vao = glGenVertexArrays(1)
            glBindVertexArray(vao)
            
            # Helper para criar VBO
            def create_vbo(index, data, size):
                if data is None or len(data) == 0: return
                vbo = glGenBuffers(1)
                glBindBuffer(GL_ARRAY_BUFFER, vbo)
                glBufferData(GL_ARRAY_BUFFER, data.nbytes, data, GL_STATIC_DRAW)
                glVertexAttribPointer(index, size, GL_FLOAT, GL_FALSE, 0, None)
                glEnableVertexAttribArray(index)

            create_vbo(0, verts, 3) # Pos
            create_vbo(1, norms, 3) # Normal
            create_vbo(2, uvs, 2)   # TexCoord
            
            # EBO
            ebo = glGenBuffers(1)
            glBindBuffer(GL_ELEMENT_ARRAY_BUFFER, ebo)
            glBufferData(GL_ELEMENT_ARRAY_BUFFER, indices.nbytes, indices, GL_STATIC_DRAW)
            
            self.vaos.append(vao)
            
            self.counts.append(indices.size)
            
            glBindVertexArray(0)

    def render(self, shader, pos, rot_y, scale=1.0):
       
        model = np.identity(4, dtype=np.float32)
        
        # Scale
        s = np.identity(4) * scale
        s[3,3] = 1
        
        # Rotation Y
        rad = np.radians(rot_y)
        c, si = np.cos(rad), np.sin(rad)
        r = np.identity(4)
        r[0,0] = c; r[0,2] = si
        r[2,0] = -si; r[2,2] = c
        
        # Translation
        t = np.identity(4)
        t[3,0] = pos[0]; t[3,1] = pos[1]; t[3,2] = pos[2]
        
        # Combina: T * R * S
        model = t @ r @ s
        
        # Envia para Shader
        loc = glGetUniformLocation(shader, "model")
        glUniformMatrix4fv(loc, 1, GL_FALSE, model)
        
        # mesh
        for i in range(len(self.vaos)):
            glBindVertexArray(self.vaos[i])
            
            if self.textures[i] != 0:
                glActiveTexture(GL_TEXTURE0)
                glBindTexture(GL_TEXTURE_2D, self.textures[i])
                glUniform1i(glGetUniformLocation(shader, "texture1"), 0)
                glUniform1i(glGetUniformLocation(shader, "useTexture"), 1)
            else:
                glUniform1i(glGetUniformLocation(shader, "useTexture"), 0)
                
            glDrawElements(GL_TRIANGLES, self.counts[i], GL_UNSIGNED_INT, None)
            glBindVertexArray(0)

class Scene:
    def __init__(self):
        self.prototypes = [] # Modelos carregados
        self.instances = []  # (id_modelo, pos, rot)
    
    def load(self, file_paths):
        for path in file_paths:
            try:
                self.prototypes.append(GLBInstance(path))
            except Exception as e:
                print(f"Erro ao carregar {path}: {e}")

    def generate_random_positions(self, count_per_model, terrain_size):
        for model_idx in range(len(self.prototypes)):
            for _ in range(count_per_model):
                x = random.uniform(-terrain_size/2, terrain_size/2)
                z = random.uniform(-terrain_size/2, terrain_size/2)
                rot = random.uniform(0, 360)
                # Y = 0 (Chão)
                self.instances.append((model_idx, [x, 0, z], rot))

    def render(self, shader):
        for idx, pos, rot in self.instances:
           
            self.prototypes[idx].render(shader, pos, rot, scale=0.015)
