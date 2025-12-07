#version 120

// Atributos de entrada (Vindos do Python)
attribute vec3 aPos;
attribute vec3 aNormal;
attribute vec2 aTexCoord;

// Variáveis para enviar ao Fragment Shader
varying vec3 FragPos;
varying vec3 Normal;
varying vec2 TexCoord;

// Matrizes
uniform mat4 model;
uniform mat4 view;
uniform mat4 projection;

void main()
{
    // Calcula posição do pixel no mundo
    FragPos = vec3(model * vec4(aPos, 1.0));
    
    // Calcula normal corrigida pela rotação do modelo
    Normal = normalize(mat3(model) * aNormal);
    
    // Repassa coordenadas de textura
    TexCoord = aTexCoord;
    
    // Posição final na tela
    gl_Position = projection * view * model * vec4(aPos, 1.0);
}