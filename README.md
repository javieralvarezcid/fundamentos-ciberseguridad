# Evaluación de riesgos en una entidad socioeducativa

Caso ficticio inspirado en la primera práctica de Fundamentos de Ciberseguridad de la UOC. Una asociación ofrece apoyo escolar y orientación digital. Cuatro profesionales usan una agenda en la nube y equipos compartidos. El alcance comprende las cuentas del personal, la agenda y sus copias.

[Cuaderno de ciberseguridad](https://javieralvarezcid.github.io/cuaderno-ciberseguridad.html#fundamentos) · [Descargar casos y código en ZIP](https://github.com/javieralvarezcid/fundamentos-ciberseguridad/archive/refs/heads/main.zip)

[MITRE ATT&CK](https://attack.mitre.org/) me ayuda a describir comportamientos con un vocabulario común. [iptables](https://netfilter.org/projects/iptables/) filtra comunicaciones y [Snort](https://www.snort.org/downloads) señala patrones. Para verificar un control, necesito contrastar las alertas con la política y los registros. Lee el registro de riesgos directamente en el navegador.

## Registro de riesgos

Probabilidad e impacto se valoran de 1 a 3. Su producto orienta el orden de revisión: 1–2 bajo, 3–4 medio y 6–9 alto. La escala es didáctica.

| Activo | Amenaza | Debilidad | Consecuencia | P × I | Medida y comprobación |
| --- | --- | --- | --- | --- | --- |
| Cuenta del personal | Suplantación | Solo se usa contraseña | Consulta o manipulación de citas | 3 × 3 = 9 | Activar un segundo factor y verificar el inicio de sesión y la recuperación con una cuenta de prueba. |
| Agenda | Borrado accidental | Restauración sin probar | Interrupción de la atención | 2 × 3 = 6 | Restaurar una copia ficticia y comprobar qué citas se recuperan y cuánto tarda. |
| Equipo compartido | Uso de una sesión que otra persona dejó abierta | Bloqueo automático desactivado | Divulgación de datos de contacto | 2 × 2 = 4 | Configurar y comprobar el bloqueo por inactividad. |

## Decisiones

1. Empezar por las cuentas. El responsable técnico activa el segundo factor, prepara un método de recuperación y explica el proceso al personal.
2. Probar una restauración. Si se pierde más de una jornada de citas, aumentar la frecuencia de copia y repetir la prueba.
3. Reevaluar tras verificar las medidas. En el primer caso, si la probabilidad baja de 3 a 1 y el impacto sigue en 3, el riesgo residual sería 3.

**Pregunta para el aula.** Si una persona no dispone de teléfono compatible, ¿qué segundo factor elegirías para que pueda incorporarse sin perder protección?

## Prácticas complementarias

- [Integridad de archivos con SHA-256](practica-integridad/) · compara una copia local con una huella de referencia. Incluye una utilidad de terminal y pruebas con datos sintéticos.
- [Ensayo de restauración en SQLite](https://gitlab.com/javieralvarezcid/backup-sqlite) · comprueba qué recupera una copia al simular un borrado.


## Los cuatro retos de Fundamentos de Ciberseguridad

Recorrido personal por Fundamentos de Ciberseguridad del Máster Universitario de Ciberseguridad y Privacidad de la UOC. Las demostraciones públicas utilizan escenarios y datos sintéticos.

| Reto | Qué trabajé | Cómo explorarlo en el portfolio |
| --- | --- | --- |
| **1. Evaluación de riesgos** | Identifiqué activos, amenazas y vulnerabilidades. Valoré las consecuencias sobre la confidencialidad, la integridad y la disponibilidad para priorizar medidas. | El [registro de riesgos del caso ficticio](#registro-de-riesgos) aplica una escala didáctica de 1 a 3. |
| **2. Criptografía** | Analicé el papel de las funciones hash, las claves públicas y las firmas digitales. Una huella permite comparar un archivo con una referencia. Una firma permite verificarlo con la clave pública correspondiente. | La [herramienta de integridad SHA-256](practica-integridad/) verifica archivos individuales y carpetas mediante un manifiesto. |
| **3. Análisis de amenazas** | Utilicé MITRE ATT&CK como referencia para clasificar comportamientos observados y relacionar el análisis con medidas defensivas. | El [registro de controles](auditoria-controles/) permite documentar los controles y sus comprobaciones de seguimiento. |
| **4. Ciberdefensa** | Trabajé con políticas de filtrado mediante iptables y alertas de detección de intrusiones mediante Snort. Revisé qué tráfico contempla cada regla y qué evidencia deja una alerta. | La [práctica interactiva de auditoría de segmentación](https://javieralvarezcid.github.io/auditoria-segmentacion.html) compara registros sintéticos con una política de comunicaciones y muestra discrepancias y controles sin evidencia. |

### Continuidad con el TFM

La [demostración pública de la auditoría del TFM](https://javieralvarezcid.github.io/tfm-auditoria.html) reúne estas competencias en un flujo de trabajo: delimitar el alcance, priorizar riesgos, vincular los hallazgos con evidencias y definir cómo verificar las mejoras.
