import pygame
import sys

pygame.init()

# 1. Configuración de la pantalla principal
WIDTH, HEIGHT = 1000, 600
screen = pygame.display.set_mode((WIDTH, HEIGHT), pygame.RESIZABLE)
pygame.display.set_caption("Interfaz con Contenedores")

# Colores (RGB)
BG_MAIN = (30, 30, 30)
COLOR_MAPA = (45, 95, 45)
COLOR_RUTA = (35, 65, 85)
COLOR_DATOS = (120, 70, 40)
COLOR_TURNOS = (90, 45, 95)
WHITE = (255, 255, 255)

font = pygame.font.SysFont(None, 24)

def render_interface():
    # Obtener dimensiones actuales por si se redimensiona
    w, h = screen.get_size()
    
    # -----------------------------------------------------------------
    # CALCULOS DE DIMENSIONES (Porcentajes)
    # -----------------------------------------------------------------
    # Anchos principales
    map_w = int(w * 0.60)     # 60% para la columna izquierda (Mapa/Ruta)
    data_w = w - map_w        # 40% para la columna derecha (Datos/Turnos)
    
    # Alturas columna izquierda
    map_h = int(h * 0.75)     # 75% alto para mapa
    route_h = h - map_h       # 25% alto para ruta (debajo del mapa)
    
    # Alturas columna derecha
    data_h = int(h * 0.30)    # 30% alto para datos
    turns_h = h - data_h      # 70% restante para turnos (debajo de datos)

    # -----------------------------------------------------------------
    # CREACIÓN DE SUPERFICIES (CONTENEDORES)
    # -----------------------------------------------------------------
    surf_mapa = pygame.Surface((map_w, map_h))
    surf_ruta = pygame.Surface((map_w, route_h))
    surf_datos = pygame.Surface((data_w, data_h))
    surf_turnos = pygame.Surface((data_w, turns_h))

    # -----------------------------------------------------------------
    # DIBUJAR DENTRO DE CADA CONTENEDOR (Coordenadas relativas 0,0)
    # -----------------------------------------------------------------
    # Contenedor Mapa
    surf_mapa.fill(COLOR_MAPA)
    surf_mapa.blit(font.render("Contenedor Mapa (60% W, 75% H)", True, WHITE), (10, 10))
    pygame.draw.rect(surf_mapa, WHITE, surf_mapa.get_rect(), 2) # Borde

    # Contenedor Ruta
    surf_ruta.fill(COLOR_RUTA)
    surf_ruta.blit(font.render("Contenedor Ruta (debajo del mapa)", True, WHITE), (10, 10))
    pygame.draw.rect(surf_ruta, WHITE, surf_ruta.get_rect(), 2)

    # Contenedor Datos
    surf_datos.fill(COLOR_DATOS)
    surf_datos.blit(font.render("Contenedor Datos (40% W, 30% H)", True, WHITE), (10, 10))
    pygame.draw.rect(surf_datos, WHITE, surf_datos.get_rect(), 2)

    # Contenedor Turnos
    surf_turnos.fill(COLOR_TURNOS)
    surf_turnos.blit(font.render("Contenedor Turnos (debajo de datos)", True, WHITE), (10, 10))
    pygame.draw.rect(surf_turnos, WHITE, surf_turnos.get_rect(), 2)

    # -----------------------------------------------------------------
    # BLIT EN LA PANTALLA PRINCIPAL (Posicionamiento absoluto)
    # -----------------------------------------------------------------
    screen.fill(BG_MAIN)
    screen.blit(surf_mapa, (0, 0))
    screen.blit(surf_ruta, (0, map_h))
    screen.blit(surf_datos, (map_w, 0))
    screen.blit(surf_turnos, (map_w, data_h))

# Bucle principal
clock = pygame.time.Clock()
running = True

while running:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

    render_interface()
    pygame.display.flip()
    clock.tick(60)

pygame.quit()
sys.exit()