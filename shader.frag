#version 120

varying vec3 FragPos;
varying vec3 Normal;
varying vec2 TexCoord;

// Texturas
uniform sampler2D texture1;
uniform int useTexture; // 1 = Sim, 0 = Não

// Iluminação e Ambiente
uniform vec3 sunPos;
uniform vec3 sunColor;
uniform vec3 skyColor;
uniform vec3 viewPos;
uniform float fogDensity;

void main()
{
    // 1. Cor Base (Textura ou Branco)
    vec4 baseColor = vec4(1.0, 1.0, 1.0, 1.0);
    if (useTexture == 1) {
        baseColor = texture2D(texture1, TexCoord);
    }
    
    // Transparência (Alpha cut-off para folhas/grama)
    if(baseColor.a < 0.1) discard;

    // 2. Iluminação (Phong Simplificado - Gera Sombra Própria)
    vec3 norm = normalize(Normal);
    vec3 lightDir = normalize(sunPos - FragPos);
    
    // Ambiente (Luz mínima que sempre existe)
    vec3 ambient = 0.4 * baseColor.rgb * skyColor;
    
    // Difusa (Luz direta do sol)
    float diff = max(dot(norm, lightDir), 0.0);
    vec3 diffuse = diff * sunColor * baseColor.rgb;
    
    // Especular (Brilho)
    vec3 viewDir = normalize(viewPos - FragPos);
    vec3 reflectDir = reflect(-lightDir, norm);
    float spec = pow(max(dot(viewDir, reflectDir), 0.0), 16.0);
    vec3 specular = vec3(0.3) * spec * sunColor;

    vec3 result = ambient + diffuse + specular;

    // 3. Fog (Neblina Exponencial)
    float dist = length(viewPos - FragPos);
    float fogFactor = exp(-fogDensity * dist * dist * 0.05); // 0.05 fator de ajuste
    fogFactor = clamp(fogFactor, 0.0, 1.0);
    
    // Mistura a cor do objeto com a cor do céu baseado na distância
    result = mix(skyColor, result, fogFactor);

    gl_FragColor = vec4(result, baseColor.a);
}