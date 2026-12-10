# Reflexión final

**¿Qué tan útil fue Claude Code?** Muy útil para el trabajo mecánico y para
encontrar cosas que yo no veía. En menos de una sesión pasé de 20 errores de
ruff a 0 sin romper un solo test, con un commit por cambio. Lo más valioso no
fue que escribiera el código, sino que pudiera pedirle que razonara antes de
actuar: por ejemplo, en R6 explicó por qué `except ValueError` cubre
exactamente los mismos casos que el `except Exception` original.

**¿Qué propuso la IA que yo no había notado?** Que un test compara dos
decimales con `==` (`cotizar` contra el total de la venta), así que mover un
`round()` o reordenar una suma podía romperlo aunque la fórmula fuera la
misma. Eso cambió cómo diseñé R3: con tree-of-thought le pedí tres opciones
evaluadas por ese riesgo, y elegimos la que conservaba el orden exacto de las
operaciones.

**¿Dónde tuve que corregir o rechazar?** En los dos intentos fallidos, y en
ambos me equivoqué al predecir qué iba a pasar. Con el prompt vago pensé que
rompería los tests y no lo hizo, pero me dio un cambio enorme imposible de
revisar y silenció el linter con `# noqa`. Con la clase `Tienda` también
pasaron los tests, pero gracias a un `__getattr__` que deja una trampa
silenciosa. En los dos casos el problema no lo detectaban los tests: lo
encontré revisando el resultado y pidiéndole a la IA que explicara sus
concesiones.

**Técnicas que mejor funcionaron:**
- *Prompt con los 4 componentes* + `CLAUDE.md`: la diferencia con el prompt
  vago fue enorme en control, no en calidad del código.
- *Few-shot* para renombres, constantes y type hints: dar 2–3 ejemplos fue
  más rápido que explicar la convención.
- *Prompt chaining* en R4: tres pasos chicos con `pytest` entre cada uno me
  dieron confianza para partir la función más grande.
- *Tree-of-thought* en R3, donde equivocarse era caro.
- *Meta-prompting* para el `CLAUDE.md`: que la IA me dijera qué contexto
  necesitaba fue mejor que adivinarlo.

**Qué aprendí:** refactorizar con IA es rápido, pero la responsabilidad sigue
siendo mía. "Los tests pasan" es necesario, no suficiente. El `CLAUDE.md` no
se escribe una vez: lo mejoré después del primer fracaso y los siguientes
prompts salieron mejor. Lo que haría distinto: escribir los tests de casos
borde desde el inicio y pedir siempre, en el formato de salida, la lista de
concesiones que hizo la IA.
