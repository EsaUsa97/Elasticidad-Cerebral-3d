import numpy as np
from mayavi import mlab
from traits.api import HasTraits, Float, Int, Enum, Button
from traitsui.api import View, Item, Group
import time

class SimuladorElasticidad(HasTraits):
    puntos = Int(15000)
    radio_foco = Float(0.15)
    pausa = Float(0.05)
    pasos = Int(100)
    escala_puntos = Float(0.03)
    foco_x = Float(0.0)
    foco_y = Float(0.0)
    foco_z = Float(0.0)
    color_foco = Enum("azul", "rojo", "verde", "amarillo")
    iniciar = Button("Iniciar Simulación")

    view = View(
        Group(
            Item('puntos'),
            Item('radio_foco'),
            Item('pausa'),
            Item('pasos'),
            Item('escala_puntos'),
            Item('foco_x'),
            Item('foco_y'),
            Item('foco_z'),
            Item('color_foco'),
            Item('iniciar', show_label=False),
        ),
        title="Control de Simulación Cerebral",
        width=400,
        resizable=True
    )

    def generar_malla_cerebro(self):
        # Malla paramétrica tipo hemisferio con pliegues simulados
        u = np.linspace(0, np.pi, 100)
        v = np.linspace(0, np.pi, 100)
        u, v = np.meshgrid(u, v)

        x = np.sin(u) * np.cos(v)
        y = np.sin(u) * np.sin(v)
        z = np.cos(u) + 0.2 * np.sin(5 * v) * np.sin(3 * u)  # Pliegues simulados

        mlab.mesh(x, y, z, color=(0.6, 0.6, 0.6), opacity=0.3)

    def _iniciar_fired(self):
        PUNTOS = self.puntos
        FOCO_X, FOCO_Y, FOCO_Z = self.foco_x, self.foco_y, self.foco_z
        RADIO_FOCO = self.radio_foco
        PASOS = self.pasos
        PAUSA = self.pausa
        ESCALA = self.escala_puntos

        # Generar puntos dentro del volumen cerebral simulado
        x = np.random.uniform(-1, 1, PUNTOS)
        y = np.random.uniform(-1, 1, PUNTOS)
        z = np.random.uniform(-0.2, 1.2, PUNTOS)

        elasticidad_base = np.ones(PUNTOS) * 0.9
        distancia = np.sqrt((x - FOCO_X)**2 + (y - FOCO_Y)**2 + (z - FOCO_Z)**2)
        indices_foco = np.where(distancia < RADIO_FOCO)
        elasticidad_base[indices_foco] = np.random.uniform(0.1, 0.3, len(indices_foco[0]))

        def mostrar_estado(x, y, z, elasticidad, progreso):
            mlab.clf()
            self.generar_malla_cerebro()

            puntos = mlab.points3d(x, y, z, elasticidad,
                                   scale_factor=ESCALA,
                                   colormap='jet',
                                   opacity=0.6,
                                   vmax=1.0, vmin=0.0)

            elasticidad_prom = np.mean(elasticidad)
            porcentaje_afectado = len(indices_foco[0]) / PUNTOS * 100

            mlab.text(0.01, 0.95, "Simulador 3D: Elasticidad Cerebral", width=0.9, color=(1, 1, 1))
            mlab.text(0.01, 0.05, f"Elasticidad promedio: {elasticidad_prom:.2f}", width=0.7, color=(0.8, 1, 0.8))
            mlab.text(0.01, 0.01, f"Afectado: {porcentaje_afectado:.1f}%", width=0.7, color=(1, 0.6, 0.6))
            mlab.text(0.8, 0.95, f"Paso: {int(progreso)}", width=0.3, color=(1, 1, 0))
            mlab.orientation_axes()
            mlab.view(azimuth=45 + progreso * 0.1, elevation=70, distance=3.5)
            mlab.draw()

        elasticidad_actual = np.zeros(PUNTOS)
        fig = mlab.figure(size=(800, 800))

        for i in range(1, PASOS + 1):
            progreso = (i / PASOS) * 100
            mascara = np.random.rand(PUNTOS) < (i / PASOS)
            elasticidad_actual[mascara] = elasticidad_base[mascara]

            if i >= PASOS * 0.1:
                elasticidad_actual[indices_foco] = elasticidad_base[indices_foco]
                elasticidad_actual = np.nan_to_num(elasticidad_actual)

            mostrar_estado(x, y, z, elasticidad_actual, progreso)
            time.sleep(PAUSA)

        mlab.show()

# --- EJECUCIÓN ---
if __name__ == '__main__':
    SimuladorElasticidad().configure_traits()