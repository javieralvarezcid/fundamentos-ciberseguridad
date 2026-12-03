# Evaluación de riesgos en una entidad socioeducativa

Caso ficticio inspirado en el Reto 1 de Fundamentos de Ciberseguridad (M1.870, UOC). Una asociación ofrece apoyo escolar y orientación digital. Cuatro profesionales usan una agenda en la nube y equipos compartidos. El alcance comprende las cuentas del personal, la agenda y sus copias.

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

## Fuentes

- [MAGERIT v3, Libro I: Método](https://administracionelectronica.gob.es/ctt/magerit/descargas).
- [INCIBE, Glosario de términos de ciberseguridad](https://www.incibe.es/sites/default/files/contenidos/guias/doc/guia_glosario_ciberseguridad_2021.pdf).


## Prácticas complementarias

- [Integridad de archivos con SHA-256](practica-integridad/) · compara una copia local con una huella de referencia. Incluye una utilidad de terminal y pruebas con datos sintéticos.
- [Ensayo de restauración en SQLite](https://gitlab.com/javieralvarezcid/backup-sqlite) · comprueba qué recupera una copia al simular un borrado.
