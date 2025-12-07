"""
Utils - Funções utilitárias
"""
from OpenGL.GL import *

def create_shader_program(vertex_source, fragment_source):
    # Vertex Shader
    vs = glCreateShader(GL_VERTEX_SHADER)
    glShaderSource(vs, vertex_source)
    glCompileShader(vs)
    if not glGetShaderiv(vs, GL_COMPILE_STATUS):
        print(f"ERRO VERTEX: {glGetShaderInfoLog(vs)}")
        return None

    # Fragment Shader
    fs = glCreateShader(GL_FRAGMENT_SHADER)
    glShaderSource(fs, fragment_source)
    glCompileShader(fs)
    if not glGetShaderiv(fs, GL_COMPILE_STATUS):
        print(f"ERRO FRAGMENT: {glGetShaderInfoLog(fs)}")
        return None

    # Link Program
    program = glCreateProgram()
    glAttachShader(program, vs)
    glAttachShader(program, fs)
    glLinkProgram(program)
    if not glGetProgramiv(program, GL_LINK_STATUS):
        print(f"ERRO LINK: {glGetProgramInfoLog(program)}")
        return None
        
    glDeleteShader(vs)
    glDeleteShader(fs)
    return program
