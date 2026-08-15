# ADR-0002: Pagos manuales con comprobante

## Estado: Aceptado

## Contexto

El propietario indicó que prefiere pagos manuales inicialmente (comprobante + aprobación), sin integración automática de pasarela de pagos en la primera versión. El servicio debe activarse y expirar de forma predecible.

## Decisión

El ciclo de pago es manual y supervisado:

1. El Propietario carga un comprobante de pago desde la web.
2. El Superadministrador lo aprueba o rechaza, registrando referencia y fecha de vencimiento.
3. El tenant queda activo hasta el vencimiento.
4. Al vencer: **7 días de gracia**.
5. Tras la gracia: **modo solo lectura** — sin consultas ni cargas, datos conservados.
6. La renovación requiere un nuevo comprobante aprobado.

## Consecuencias

- Positivas: simplicidad, sin dependencia de pasarela, control humano de cada pago.
- Negativas: carga operativa manual para el superadministrador; posible fricción para el cliente.

## Alternativas consideradas

- Stripe automático (descartado: el propietario eligió manual en la entrevista).
- Mercado Pago automático (descartado por la misma decisión).
- Acceso hasta revisión manual sin vencimiento (descartado: sin límite claro).
- Eliminar datos tras vencer (descartado: destrucción irreversible no deseada).
