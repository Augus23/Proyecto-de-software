from src import funciones

while True:
    print('1) Sumar')
    print('2) Restar')
    print('3) Dividir')
    print('4) Multiplicar')
    print('5) Salir')
    opcion=int(input('Seleccione una opción (el número): '))
    nro1 = float(input('Ingrese el primer número: '))
    nro2 = float(input('Ingrese el segundo número: '))
    match opcion:
        case 1:
            print('El resultado es: ',funciones.sumar(nro1,nro2))
        case 2:
            print('El resultado es: ',funciones.restar(nro1,nro2))
        case 3:
            print('El resultado es: ',funciones.dividir(nro1,nro2))
        case 4:
            print('El resultado es: ',funciones.multiplicar(nro1,nro2))
        case 5:
            print('Saliendo...') 
            break
        case _: print('Operación inválida')