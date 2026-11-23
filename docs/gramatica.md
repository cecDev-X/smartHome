# Gramática del lenguaje SmartHome

## Convenciones

La gramática se expresa en EBNF. Los literales entre comillas son palabras reservadas u operadores. Las palabras reservadas no distinguen mayúsculas de minúsculas; el lexer conserva el lexema original y el AST normaliza los comandos a mayúsculas.

```ebnf
programa             = { salto_linea }, instruccion,
                       { salto_linea, { salto_linea }, instruccion },
                       { salto_linea } ;

instruccion          = comando_dispositivo | listar | notificar
                     | enviar_correo | condicional ;

comando_dispositivo = comando, identificador ;
comando              = "ENCENDER" | "APAGAR" | "ACTIVAR"
                     | "DESACTIVAR" | "ABRIR" | "CERRAR"
                     | "CONSULTAR" ;
listar               = "LISTAR", "DISPOSITIVOS" ;
notificar            = "NOTIFICAR", cadena ;
enviar_correo        = "ENVIAR", "CORREO", "A", cadena,
                       "MENSAJE", cadena ;
condicional          = "SI", identificador, comparador, valor,
                       "ENTONCES", accion_condicional ;
accion_condicional   = comando_dispositivo | notificar ;
comparador           = "==" | "!=" | ">" | "<" | ">=" | "<=" ;
valor                = numero | identificador | cadena ;

identificador        = ( letra | "_" ), { letra | digito | "_" } ;
numero               = digito, { digito }, [ ".", digito, { digito } ] ;
cadena               = '"', { caracter_cadena | escape }, '"' ;
escape               = "\\\"" | "\\\\" | "\\n" | "\\r" | "\\t" ;
salto_linea          = "\n" | "\r" | "\r\n" ;
letra                = "A"…"Z" | "a"…"z" ;
digito               = "0"…"9" ;
caracter_cadena      = ? cualquier carácter salvo comilla, barra inversa o salto de línea ? ;
```

Los espacios horizontales separan tokens y se ignoran. El salto de línea sí genera un token porque delimita instrucciones. Un programa solo con espacios o líneas vacías produce `EMPTY_PROGRAM`.

## Decisiones del Sprint 1

- Cada instrucción ocupa una sola línea.
- Se admiten líneas vacías iniciales, intermedias y finales.
- Después de `ENTONCES` solo se acepta un comando de dispositivo o `NOTIFICAR`; no se admiten condicionales anidados.
- El correo es una cadena: su formato no se valida semánticamente.
- No existe signo para números ni notación exponencial.
- Los identificadores contienen únicamente ASCII y no pueden comenzar con un número. Se conserva su escritura original.

## Ejemplos válidos

```text
encender Luz_Sala
LISTAR DISPOSITIVOS
NOTIFICAR "Temperatura alta"
ENVIAR CORREO A "usuario@ejemplo.com" MENSAJE "Alarma activada"
SI temperatura > 30 ENTONCES ENCENDER ventilador1
SI estado == ENCENDIDA ENTONCES APAGAR luz_sala
```

## Ejemplos inválidos

```text
ENCENDER
PRENDER luz_sala
ENCENDER luz@
NOTIFICAR "sin cierre
SI temperatura > ENTONCES APAGAR ventilador1
SI x == 1 ENTONCES SI y == 2 ENTONCES NOTIFICAR "no"
```
