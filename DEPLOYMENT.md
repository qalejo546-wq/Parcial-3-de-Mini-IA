# 🚀 Guía de Despliegue en GitHub

Esta guía te ayuda a subir el proyecto Aria a GitHub.

## Paso 1: Crear repositorio en GitHub

1. Accede a [github.com](https://github.com) y crea una cuenta si no tienes
2. Haz clic en "New repository" (botón verde)
3. Rellena los datos:
   - **Repository name**: `aria` (o el nombre que prefieras)
   - **Description**: "Mini IA local en Python - 100% funcional sin APIs"
   - **Public** (para que sea visible)
   - **NO inicialices con README** (ya tenemos uno)
4. Haz clic en "Create repository"

## Paso 2: Configurar Git en tu máquina

```bash
# Configura tu usuario de Git (solo primera vez)
git config --global user.name "Tu Nombre"
git config --global user.email "tu@email.com"

# Si usas SSH (recomendado):
# Genera clave SSH (sigue las instrucciones)
ssh-keygen -t ed25519 -C "tu@email.com"

# Agrega la clave pública a GitHub:
# Settings → SSH and GPG keys → New SSH key
```

## Paso 3: Inicializar y subir el proyecto

```bash
# Entra en la carpeta del proyecto
cd aria

# Inicializa git
git init

# Agrega todos los archivos
git add .

# Verifica qué se va a subir
git status

# Haz el primer commit
git commit -m "feat: Aria - Mini IA local inicial"

# Vincula con tu repositorio remoto
git remote add origin git@github.com:tuusuario/aria.git

# Sube a la rama main
git branch -M main
git push -u origin main
```

## Paso 4: Actualizar el repositorio en el futuro

```bash
# Hacer cambios en los archivos...

# Agregar cambios
git add .

# Commit con mensaje descriptivo
git commit -m "fix: Mejorar detección de intenciones"

# Subir cambios
git push
```

## Estructura de commits recomendados

Usa mensajes claros:

```
feat: Agregar nueva herramienta
fix: Corregir bug en calculadora
docs: Actualizar README
test: Agregar tests para conversión de unidades
refactor: Limpiar código de intents.py
```

## Archivos importantes a ignorar

El archivo `.gitignore` ya está configurado para excluir:
- `__pycache__/` - Caché de Python
- `*.pyc` - Archivos compilados
- `venv/` - Entorno virtual
- `notes/` - Notas del usuario
- `memory.json` - Datos persistentes del usuario
- `aria.log` - Archivo de log

## Autenticar con GitHub

Si GitHub pide contraseña (en lugar de SSH):

```bash
# Usa un token en lugar de contraseña:
# 1. Accede a Settings → Developer settings → Personal access tokens
# 2. Genera un nuevo token (rama main)
# 3. Usa el token como contraseña
```

## Sincronizar cambios desde GitHub

Si editas directamente en GitHub (ej: README):

```bash
# Descargar cambios remotos
git pull origin main

# Resuelve conflictos si los hay
git status

# Continúa después de resolver
git add .
git commit -m "Merge cambios de GitHub"
```

## Troubleshooting

### Error: "fatal: destination path 'origin' already exists"

```bash
git remote remove origin
git remote add origin git@github.com:tuusuario/aria.git
```

### Error: "Permission denied (publickey)"

```bash
# Verifica que tu clave SSH está en el agente
ssh-add ~/.ssh/id_ed25519

# Prueba conexión
ssh -T git@github.com
```

### Error: "branch doesn't have upstream tracking"

```bash
git push -u origin main
```

## ¡Listo! 🎉

Tu proyecto está en GitHub. Ahora puedes:

- ⭐ Compartir el enlace con otros
- 🔗 Usarlo en tu portfolio
- 📥 Recibir contribuciones
- 🐛 Gestionar issues
- 🔀 Usar Pull Requests para cambios

Ejemplo de README en GitHub:
```
# Aria - Mini IA Local

🤖 Asistente de IA completamente local en Python, sin APIs externas.

[README detallado aquí...]

Instrucciones: python3 main.py
```

¡Buena suerte! 🚀
