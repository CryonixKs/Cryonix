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
