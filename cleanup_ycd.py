import os
import re
from pathlib import Path

def find_animation_files(config_path):
    """Lee el archivo de configuración y extrae los nombres de diccionarios YCD en uso"""
    ycd_in_use = set()
    
    if not os.path.exists(config_path):
        print(f"❌ ERROR: No se encontró el archivo de configuración:")
        print(f"   {config_path}")
        return ycd_in_use
    
    with open(config_path, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # Patrón específico para el formato: {"nombre@animation", ...}
    # Captura el primer string después de { en cada línea
    pattern = r'\{\s*["\']([^"\']+)["\']'
    matches = re.findall(pattern, content)
    
    print(f"🔍 DEBUG - Diccionarios encontrados en el archivo:")
    for match in matches[:10]:  # Mostrar los primeros 10
        print(f"   - {match}")
    if len(matches) > 10:
        print(f"   ... y {len(matches) - 10} más")
    print()
    
    for match in matches:
        # Extraer el nombre base del diccionario
        # Ejemplos: "2man2head@animation" -> "2man2head"
        #          "walk2@spider" -> "walk2"
        clean_name = match.strip().lower()
        
        # Agregar el nombre completo
        ycd_in_use.add(clean_name)
        
        # Si tiene @, extraer la parte antes de @
        if '@' in clean_name:
            base_name = clean_name.split('@')[0]
            ycd_in_use.add(base_name)
            
            # También agregar todo hasta el @
            full_dict = clean_name.split('@')[0] + '@' + clean_name.split('@')[1]
            ycd_in_use.add(full_dict)
    
    return ycd_in_use

def find_ycd_files(directory):
    """Encuentra todos los archivos YCD en el directorio especificado"""
    ycd_files = {}
    
    if not os.path.exists(directory):
        print(f"❌ ERROR: No se encontró el directorio de archivos YCD:")
        print(f"   {directory}")
        return ycd_files
    
    for root, dirs, files in os.walk(directory):
        for file in files:
            if file.lower().endswith('.ycd'):
                full_path = os.path.join(root, file)
                # Nombre sin extensión
                full_name = os.path.splitext(file)[0].lower()
                ycd_files[full_name] = full_path
    
    print(f"🔍 DEBUG - Archivos YCD encontrados:")
    for ycd_name in sorted(list(ycd_files.keys())[:10]):
        print(f"   - {ycd_name}.ycd")
    if len(ycd_files) > 10:
        print(f"   ... y {len(ycd_files) - 10} más")
    print()
    
    return ycd_files

def identify_unused_ycd(config_path, ycd_directory):
    """Identifica archivos YCD que no están en uso"""
    print("=" * 60)
    print("PASO 1: Escaneando configuración de animaciones...")
    print("=" * 60)
    ycd_in_use = find_animation_files(config_path)
    
    if not ycd_in_use:
        print("⚠️  No se encontraron diccionarios YCD o hubo un error\n")
        return {}, set()
    
    print(f"✅ Total de referencias encontradas: {len(ycd_in_use)}\n")
    
    print("=" * 60)
    print("PASO 2: Escaneando archivos YCD en directorio...")
    print("=" * 60)
    ycd_files = find_ycd_files(ycd_directory)
    
    if not ycd_files:
        print("⚠️  No se encontraron archivos YCD\n")
        return {}, ycd_in_use
    
    print(f"✅ Total de archivos YCD encontrados: {len(ycd_files)}\n")
    
    print("=" * 60)
    print("PASO 3: Comparando archivos YCD con configuración...")
    print("=" * 60)
    
    # Identificar YCD no utilizados
    unused_ycd = {}
    used_ycd = {}
    
    for ycd_name, ycd_path in ycd_files.items():
        is_used = False
        matched_dict = None
        
        # Verificar coincidencia exacta
        if ycd_name in ycd_in_use:
            is_used = True
            matched_dict = ycd_name
        
        # Verificar si el nombre del YCD coincide con algún diccionario
        if not is_used:
            for dict_name in ycd_in_use:
                # Extraer parte base de ambos
                ycd_base = ycd_name.split('@')[0] if '@' in ycd_name else ycd_name
                dict_base = dict_name.split('@')[0] if '@' in dict_name else dict_name
                
                # Comparar bases
                if ycd_base == dict_base:
                    is_used = True
                    matched_dict = dict_name
                    break
                
                # Comparar nombres completos
                if ycd_name == dict_name:
                    is_used = True
                    matched_dict = dict_name
                    break
        
        if is_used:
            used_ycd[ycd_name] = (ycd_path, matched_dict)
            print(f"✅ EN USO: {ycd_name}.ycd (coincide con: {matched_dict})")
        else:
            unused_ycd[ycd_name] = ycd_path
            print(f"❌ NO USADO: {ycd_name}.ycd")
    
    print()
    print(f"📊 Resumen: {len(used_ycd)} en uso, {len(unused_ycd)} sin usar\n")
    
    return unused_ycd, ycd_in_use

def delete_unused_ycd(unused_ycd, dry_run=True):
    """Elimina archivos YCD no utilizados"""
    if not unused_ycd:
        print("✅ ¡Perfecto! No se encontraron archivos YCD sin usar")
        return
    
    print(f"\n{'=' * 60}")
    print(f"⚠️  ARCHIVOS MARCADOS PARA ELIMINAR ({len(unused_ycd)}):")
    print(f"{'=' * 60}\n")
    
    for ycd_name, ycd_path in unused_ycd.items():
        print(f"🗑️  {ycd_name}.ycd")
        print(f"    📂 {ycd_path}")
        
        if not dry_run:
            try:
                os.remove(ycd_path)
                print(f"    ✅ ELIMINADO")
            except Exception as e:
                print(f"    ❌ Error: {e}")
        print()

# USO DEL SCRIPT
if __name__ == "__main__":
    # AJUSTA ESTAS RUTAS
    CONFIG_FILE = r"C:\Users\admin\Desktop\server\resources\[animaciones]\rpemotes\client\AnimationList.lua"
    YCD_DIRECTORY = r"C:\Users\admin\Desktop\server\resources\[animaciones]\rpemotes\stream\[Custom Emotes]\Whitecustom"
    
    print("\n" + "=" * 60)
    print("LIMPIADOR DE ARCHIVOS YCD NO UTILIZADOS")
    print("=" * 60)
    print(f"\n📄 Configuración: {CONFIG_FILE}")
    print(f"📂 Directorio YCD: {YCD_DIRECTORY}\n")
    
    if not os.path.exists(CONFIG_FILE):
        print(f"❌ El archivo de configuración no existe.\n")
        input("Presiona ENTER para salir...")
        exit(1)
    
    if not os.path.exists(YCD_DIRECTORY):
        print(f"❌ El directorio de archivos YCD no existe.\n")
        input("Presiona ENTER para salir...")
        exit(1)
    
    print("⚠️  MODO ANÁLISIS - No se eliminará nada todavía\n")
    unused, in_use = identify_unused_ycd(CONFIG_FILE, YCD_DIRECTORY)
    
    if unused:
        delete_unused_ycd(unused, dry_run=True)
        print("=" * 60)
        print("REVISA CUIDADOSAMENTE LA LISTA ANTERIOR")
        print("=" * 60)
        print("\n❓ ¿Eliminar los archivos marcados? (escribe 'ELIMINAR'): ", end="")
        respuesta = input().strip()
        if respuesta == 'ELIMINAR':
            print("\n🗑️  Eliminando archivos...\n")
            delete_unused_ycd(unused, dry_run=False)
            print("✅ Proceso completado")
        else:
            print("❌ Cancelado - No se eliminó nada")
    else:
        print("✅ Todos los archivos YCD están en uso")
    
    input("\nPresiona ENTER para salir...")
