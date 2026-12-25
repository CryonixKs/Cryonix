# Cryonix — build experimental

Esta rama mantiene intacta la build normal y añade una copia ejecutable de pruebas.

## Ejecutar

```powershell
python -m pip install -r requirements.txt
python Cryonix_eye_test.py
```

## HOSTILE TAKEOVER

- El primer intento de cerrar la ventana (X o ESC) se intercepta una sola vez.
- Cryonix muestra un cursor falso desplazado y un mensaje; el puntero real no se mueve.
- El estado hostil se guarda en `%USERPROFILE%\.cryonix_test\hostile_state.json`.
- Al volver a abrir la build experimental, Cryonix conserva el estado enojado.
- El segundo intento de cierre termina la aplicación normalmente.
- En TAB están los botones **PROBAR HOSTILE TAKEOVER** y **PEDIR PERDÓN**.

## Aislamiento

La build experimental usa `%USERPROFILE%\.cryonix_test\` para ajustes y memoria. La build normal continúa usando `%USERPROFILE%\.cryonix\`. No se modifica ni reemplaza `Cryonix_eye.py`.

## Pruebas automáticas

```powershell
python -m unittest tests.test_hostile_takeover
```

## Modo compacto (experimental)

- `F7`: alterna entre ventana normal y modo compacto (380×300).
- `F8`: fija/desfija la ventana compacta sobre las demás ventanas.
- `F9`: activa/desactiva click-through mientras está en modo compacto.
- Si click-through está activo, `Ctrl+Alt+F9` lo desactiva globalmente para recuperar el control.
- Al estar en modo compacto y la ventana no tener el foco, los diálogos aparecen como burbujas sobre el ojo.
- Click-through y fijado solo se habilitan en modo compacto. Al volver al modo normal se desactivan.
- En sistemas que no sean Windows, pin/click-through no están disponibles; el modo compacto y las burbujas sí.


### Marco de ventana personalizado
La build experimental usa una barra propia sin los controles nativos de Windows, tanto en modo normal como compacto. Incluye minimizar, maximizar/restaurar y cerrar; la barra permite arrastrar la ventana. Los botones tienen estados hover y pequeños destellos glitch. El botón cerrar conserva el comportamiento de Hostile Takeover.
