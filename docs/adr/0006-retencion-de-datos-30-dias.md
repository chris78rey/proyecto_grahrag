# ADR-0006: Retención de datos 30 días

## Estado: Aceptado

## Contexto

El servicio maneja conversaciones, auditoría operativa y documentos empresariales. Se debe definir cuánto tiempo se conserva cada tipo de dato.

## Decisión

- **Conversaciones y auditoría operativa**: se conservan **30 días** y luego se eliminan automáticamente.
- **Fuentes documentales**: se conservan mientras la organización exista o hasta que solicite su eliminación (con exportación previa disponible).
- Los datos nunca se usan para entrenar modelos.

## Consecuencias

- Positivas: privacidad reforzada, superficie de ataque reducida, cumplimiento más sencillo.
- Negativas: la auditoría histórica se pierde a los 30 días; incidentes antiguos requieren mecanismos alternativos de registro.

## Alternativas consideradas

- Conservar indefinidamente (descartado: mayor riesgo y superficie).
- Auditoría de 1 año con conversaciones 90 días (descartado: el propietario eligió privacidad máxima).
