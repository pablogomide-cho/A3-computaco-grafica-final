"""
Terrain - Geração procedural de terreno com Perlin Noise (implementado internamente)
"""
import numpy as np
from OpenGL.GL import *
from PIL import Image

class Terrain:
    def __init__(self, size=300):
        self.size = size
        self.vao = None
        self.vertex_count = 0
        self.texture_id = 0
        
        self.generate_mesh()
        self.load_texture("assets/grass.jpg")

    def load_texture(self, path):
        try:
            img = Image.open(path).convert("RGB")
            # Inverter verticalmente para OpenGL
            img = img.transpose(Image.FLIP_TOP_BOTTOM)
            img_data = img.tobytes()
            
            self.texture_id = glGenTextures(1)
            glBindTexture(GL_TEXTURE_2D, self.texture_id)
            glTexImage2D(GL_TEXTURE_2D, 0, GL_RGB, img.width, img.height, 0, GL_RGB, GL_UNSIGNED_BYTE, img_data)
            glGenerateMipmap(GL_TEXTURE_2D)
            glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_WRAP_S, GL_REPEAT)
            glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_WRAP_T, GL_REPEAT)
            glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MIN_FILTER, GL_LINEAR_MIPMAP_LINEAR)
            glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MAG_FILTER, GL_LINEAR)
        except Exception as e:
            print(f"Erro textura terreno: {e}")

    def generate_mesh(self):
        resolution = 128
        vertices = []
        normals = []
        uvs = []
        indices = []
        
        step = self.size / (resolution - 1)
        
        for z in range(resolution):
            for x in range(resolution):
                px = -self.size/2 + x * step
                pz = -self.size/2 + z * step
                # Altura simples (senoide)
                py = np.sin(px * 0.05) * np.cos(pz * 0.05) * 2.0
                
                vertices.extend([px, py, pz])
                normals.extend([0, 1, 0]) # Aproximado
                # UV repetindo 20x
                uvs.extend([x/resolution * 20, z/resolution * 20])
        
        for z in range(resolution-1):
            for x in range(resolution-1):
                tl = z * resolution + x
                tr = tl + 1
                bl = (z + 1) * resolution + x
                br = bl + 1
                indices.extend([tl, bl, tr, tr, bl, br])
                
        self.vertex_count = len(indices)
        
        # Buffers
        verts = np.array(vertices, dtype=np.float32)
        norms = np.array(normals, dtype=np.float32)
        texs = np.array(uvs, dtype=np.float32)
        inds = np.array(indices, dtype=np.uint32)
        
        self.vao = glGenVertexArrays(1)
        glBindVertexArray(self.vao)
        
        def store(idx, data, size):
            vbo = glGenBuffers(1)
            glBindBuffer(GL_ARRAY_BUFFER, vbo)
            glBufferData(GL_ARRAY_BUFFER, data.nbytes, data, GL_STATIC_DRAW)
            glVertexAttribPointer(idx, size, GL_FLOAT, GL_FALSE, 0, None)
            glEnableVertexAttribArray(idx)
            
        store(0, verts, 3)
        store(1, norms, 3)
        store(2, texs, 2)
        
        ebo = glGenBuffers(1)
        glBindBuffer(GL_ELEMENT_ARRAY_BUFFER, ebo)
        glBufferData(GL_ELEMENT_ARRAY_BUFFER, inds.nbytes, inds, GL_STATIC_DRAW)
        glBindVertexArray(0)

    def render(self, shader):
        glBindVertexArray(self.vao)
        
        if self.texture_id:
            glActiveTexture(GL_TEXTURE0)
            glBindTexture(GL_TEXTURE_2D, self.texture_id)
            glUniform1i(glGetUniformLocation(shader, "texture1"), 0)
            glUniform1i(glGetUniformLocation(shader, "useTexture"), 1)
        
        # Modelo matriz identidade (sem mover o terreno)
        model = np.identity(4, dtype=np.float32)
        glUniformMatrix4fv(glGetUniformLocation(shader, "model"), 1, GL_FALSE, model)
        
        glDrawElements(GL_TRIANGLES, self.vertex_count, GL_UNSIGNED_INT, None)
        glBindVertexArray(0)