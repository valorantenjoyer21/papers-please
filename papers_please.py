import pygame
import random
import sys
from datetime import datetime, timedelta

# Configuración
WIDTH, HEIGHT = 950, 750
FPS = 60

# Colores Arstotzkanos
BG_COLOR = (30, 32, 30)
DESK_COLOR = (50, 52, 50)
PAPER_COLOR = (240, 235, 210)
PERMIT_COLOR = (210, 230, 240)
TEXT_COLOR = (45, 42, 40)
WHITE = (220, 220, 210)
GREEN = (55, 160, 55)
RED = (190, 50, 50)
GOLD = (200, 180, 50)
STAMP_FONT_COLOR = (120, 40, 40)

# Fecha del Juego
TODAY = datetime(2023, 11, 23)

def gen_date(valid=True):
    days = random.randint(1, 60)
    delta = timedelta(days=days)
    if valid: return (TODAY + delta).strftime("%d-%m-%Y")
    else: return (TODAY - delta).strftime("%d-%m-%Y")

class Visitor:
    def __init__(self, day):
        self.name = random.choice(["Ivan", "Boris", "Sergei", "Natalia", "Dimitri", "Elena"]) + " " + random.choice(["Vorkov", "Petrov", "Sokolov", "Draskov"])
        self.country = random.choice(["Arstotzka", "Kolechia", "Impor", "Antegria", "Obristan", "Republia"])
        self.expiry = gen_date(random.random() > (0.15 + day*0.05)) # Más probable que venza en días altos
        
        # Generar "Foto" aleatoria (Colores de pelo, ojos, piel)
        self.skin = (random.randint(180, 255), random.randint(140, 200), random.randint(100, 150))
        self.hair = random.choice([(50, 30, 20), (180, 150, 50), (100, 100, 100)])
        
        # Lógica de validez (Reglas acumulativas)
        self.is_valid = True
        self.reason = ""
        self.has_permit = True
        self.permit_name = self.name
        
        # CRITERIO 1: Vencimiento
        if datetime.strptime(self.expiry, "%d-%m-%Y") < TODAY:
            self.is_valid = False
            self.reason = "Pasaporte Vencido"

        # CRITERIO 2: Nombres (Día 2+)
        if day >= 2:
            if random.random() < 0.2:
                self.permit_name = self.name[::-1][:8] # Nombre al revés
                self.is_valid = False
                self.reason = "Nombres no coinciden"
        
        # CRITERIO 3: Permiso de Entrada (Día 3+)
        if day >= 3:
            if random.random() < 0.25:
                self.has_permit = False
                self.is_valid = False
                self.reason = "Falta Permiso"

        # CRITERIO 4: Países Prohibidos (Día 4+)
        if day >= 4:
            if self.country == "Kolechia":
                self.is_valid = False
                self.reason = "País Prohibido"

        # CRITERIO 5: Sello de Salud (Día 5+)
        self.has_health = True
        if day >= 5:
            if random.random() < 0.3:
                self.has_health = False
                self.is_valid = False
                self.reason = "Falta Sello de Salud"

class Game:
    def __init__(self):
        pygame.init()
        self.screen = pygame.display.set_mode((WIDTH, HEIGHT))
        pygame.display.set_caption("Papers Please: El Puesto Fronterizo")
        self.clock = pygame.time.Clock()
        self.font_main = pygame.font.SysFont("Verdana", 24, bold=True)
        self.font_ui = pygame.font.SysFont("Courier New", 15, bold=True)
        self.font_doc = pygame.font.SysFont("Courier New", 13, bold=True)
        
        self.day = 1
        self.mistakes = 0
        self.state = "START"
        self.init_day()

    def init_day(self):
        self.visitors_left = random.randint(5, 8)
        self.current_visitor = Visitor(self.day)
        self.day_correct = 0
        self.rules = self.get_rules()

    def get_rules(self):
        rules = [f"FECHA ACTUAL: {TODAY.strftime('%d-%m-%Y')}", "1. Pasaporte no puede estar vencido."]
        if self.day >= 2: rules.append("2. Nombre en Pasaporte debe coincidir con Permiso.")
        if self.day >= 3: rules.append("3. Se requiere Permiso de Entrada obligatorio.")
        if self.day >= 4: rules.append("4. Ciudadanos de Kolechia tienen prohibido el paso.")
        if self.day >= 5: rules.append("5. Se requiere Sello de Salud en el permiso.")
        return rules

    def draw_character(self, x, y):
        v = self.current_visitor
        # Cara
        pygame.draw.rect(self.screen, v.skin, (x, y, 100, 120))
        # Pelo
        pygame.draw.rect(self.screen, v.hair, (x, y, 100, 30))
        # Ojos
        pygame.draw.circle(self.screen, (30, 30, 30), (x+30, y+50), 4)
        pygame.draw.circle(self.screen, (30, 30, 30), (x+70, y+50), 4)
        # Ropa
        pygame.draw.rect(self.screen, (60, 60, 80), (x-10, y+120, 120, 40))

    def draw(self):
        self.screen.fill(BG_COLOR)
        
        if self.state == "START":
            self.draw_center("ORDEN DEL DÍA", self.font_main, GOLD, HEIGHT//2 - 100)
            self.draw_center(f"DÍA {self.day}", self.font_main, WHITE, HEIGHT//2 - 50)
            y = HEIGHT//2 + 20
            for r in self.rules:
                self.draw_center(r, self.font_ui, WHITE, y)
                y += 30
            self.draw_center("Presiona ENTER para abrir la frontera", self.font_ui, GREEN, HEIGHT - 100)

        elif self.state == "WORK":
            # Escritorio y Ventanilla
            pygame.draw.rect(self.screen, DESK_COLOR, (0, 300, WIDTH, 450))
            pygame.draw.line(self.screen, WHITE, (0, 300), (WIDTH, 300), 3)
            
            # Persona en ventanilla
            self.draw_character(WIDTH//2 - 50, 100)
            
            # DOCUMENTO 1: Pasaporte
            pass_rect = pygame.Rect(50, 340, 240, 320)
            pygame.draw.rect(self.screen, PAPER_COLOR, pass_rect, border_radius=8)
            pygame.draw.rect(self.screen, (50, 20, 20), (60, 350, 220, 40))
            self.txt("PASAPORTE", self.font_doc, WHITE, 170, 370)
            
            v = self.current_visitor
            self.txt(f"NAME: {v.name}", self.font_doc, TEXT_COLOR, 65, 410, False)
            self.txt(f"COUNTRY: {v.country}", self.font_doc, TEXT_COLOR, 65, 440, False)
            self.txt(f"EXPIRY: {v.expiry}", self.font_doc, RED if "Vencido" in v.reason and random.random()>0.8 else TEXT_COLOR, 65, 470, False)
            
            # Mini Foto en Pasaporte
            pygame.draw.rect(self.screen, v.skin, (130, 520, 80, 100))
            pygame.draw.rect(self.screen, v.hair, (130, 520, 80, 20))

            # DOCUMENTO 2: Permiso (Día 3+)
            if self.day >= 3 and v.has_permit:
                perm_rect = pygame.Rect(320, 360, 240, 280)
                pygame.draw.rect(self.screen, PERMIT_COLOR, perm_rect, border_radius=8)
                self.txt("PERMISO ENTRADA", self.font_doc, TEXT_COLOR, 440, 380)
                self.txt(f"NAME: {v.permit_name}", self.font_doc, TEXT_COLOR, 335, 420, False)
                if self.day >= 5:
                    sc = GREEN if v.has_health else RED
                    st = "APTO" if v.has_health else "X"
                    pygame.draw.circle(self.screen, sc, (500, 580), 30, 2)
                    self.txt(st, self.font_doc, sc, 500, 580)
                    self.txt("SALUD", self.font_doc, sc, 500, 620)

            # Botones de Sello
            app_btn = pygame.Rect(650, 380, 250, 80)
            den_btn = pygame.Rect(650, 500, 250, 80)
            pygame.draw.rect(self.screen, GREEN, app_btn, border_radius=15)
            pygame.draw.rect(self.screen, RED, den_btn, border_radius=15)
            self.txt("APROBAR (A)", self.font_main, WHITE, 775, 420)
            self.txt("DENEGAR (D)", self.font_main, WHITE, 775, 540)
            
            # Instrucciones rápidas en mesa
            pygame.draw.rect(self.screen, (40, 40, 40), (620, 20, 310, 180), border_radius=5)
            self.txt("REGLAS VIGENTES", self.font_ui, GOLD, 775, 45)
            for i, r in enumerate(self.rules):
                self.txt(r, self.font_doc, WHITE, 630, 75 + i*20, False)

            self.txt(f"Visitantes: {self.visitors_left} | Errores: {self.mistakes}", self.font_ui, WHITE, 20, HEIGHT - 30, False)

        elif self.state == "RESULT":
            self.draw_center(f"DÍA {self.day} COMPLETADO", self.font_main, WHITE, 200)
            self.draw_center(f"Aciertos hoy: {self.day_correct}", self.font_ui, GREEN, 280)
            self.draw_center(f"Errores acumulados: {self.mistakes}", self.font_ui, RED, 310)
            self.draw_center("ENTER para SIGUIENTE DÍA", self.font_ui, WHITE, 500)

        elif self.state == "END":
            self.draw_center("EVALUACIÓN FINAL", self.font_main, GOLD, 150)
            res = "EXCELENTE" if self.mistakes == 0 else ("BUENO" if self.mistakes < 3 else "DESPEDIDO")
            self.draw_center(f"RESULTADO: {res}", self.font_main, WHITE, 250)
            self.draw_center(f"Total Errores: {self.mistakes}", self.font_ui, RED, 320)
            self.draw_center("GLORIA A ARSTOTZKA", self.font_main, WHITE, 450)
            self.draw_center("Presiona R para reiniciar", self.font_ui, WHITE, 600)

        pygame.display.flip()

    def txt(self, text, font, color, x, y, center=True):
        img = font.render(text, True, color)
        if center: self.screen.blit(img, (x - img.get_width()//2, y - img.get_height()//2))
        else: self.screen.blit(img, (x, y))

    def draw_center(self, text, font, color, y):
        self.txt(text, font, color, WIDTH//2, y)

    def process(self, app):
        if app == self.current_visitor.is_valid:
            self.day_correct += 1
        else:
            self.mistakes += 1

        self.visitors_left -= 1
        if self.visitors_left > 0:
            self.current_visitor = Visitor(self.day)
        else:
            self.state = "RESULT"

    def run(self):
        while True:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    pygame.quit(); sys.exit()
                
                if event.type == pygame.KEYDOWN:
                    if self.state == "START" and event.key == pygame.K_RETURN: self.state = "WORK"
                    elif self.state == "RESULT" and event.key == pygame.K_RETURN:
                        if self.day < 5: self.day += 1; self.init_day(); self.state = "START"
                        else: self.state = "END"
                    elif self.state == "END" and event.key == pygame.K_r: self.__init__()
                    elif self.state == "WORK":
                        if event.key == pygame.K_a: self.process(True)
                        if event.key == pygame.K_d: self.process(False)

                if event.type == pygame.MOUSEBUTTONDOWN and self.state == "WORK":
                    x, y = event.pos
                    if 650 <= x <= 900:
                        if 380 <= y <= 460: self.process(True)
                        elif 500 <= y <= 580: self.process(False)

            self.draw()
            self.clock.tick(FPS)

if __name__ == "__main__":
    Game().run()
