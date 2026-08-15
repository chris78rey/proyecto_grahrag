# ADR-0007: Canales web y Telegram

## Estado: Aceptado

## Contexto

El servicio se ofrece desde una aplicación web adaptable y un bot de Telegram. Se debe definir qué funcionalidad expone cada canal.

## Decisión

- **Web (Next.js)**: canal completo — gestión de organización, invitaciones, documentos, consultas, suscripciones/comprobantes y administración.
- **Telegram (bot)**: canal de **consulta solamente** — preguntas, respuestas con citas y estado de cuota. La vinculación se hace contra una identidad ya existente (email/Google).

## Consecuencias

- Positivas: complejidad reducida del bot; la web concentra la superficie administrativa; el bot cubre el caso de uso de "consultar rápido desde el móvil".
- Negativas: los usuarios de solo-Telegram no pueden gestionar nada; se necesita web para alta y gestión.

## Alternativas consideradas

- Telegram con carga de documentos (descartado: complejidad y UX pobre para subida).
- Paridad completa web/Telegram (descartado: duplica la superficie de mantenimiento).
