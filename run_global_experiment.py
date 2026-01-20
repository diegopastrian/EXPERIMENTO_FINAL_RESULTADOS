import subprocess
import os
import sys
import time

# =============================================================================
# 1. DEFINICIÓN DE LOS 4 TEXTOS (HARDCODED)
# =============================================================================
TEXTS_CONTENT = {
    "escenario1": "brother just look italy case first few case came 31st jan now italy top the death list corona viruse cases boom very fast medical facility is also not good in south east asia and you have neighbor worst conditions your government be very careful",
    
    "escenario2": "this quarantine has kicked my depression up a couple notches thanks to my work and routine being void now and im effectively avoiding my phone now bc everyone is nuts sending corona stuff dont blame them but christ the anxiety is driving me up the wall",
    
    "escenario3": "update our action center has been udpated with more information about restaurant shutdowns and disaster financing options for smbs",
    
    "escenario4": "why dont youwake me up when corona ends"
}

# =============================================================================
# 2. CONFIGURACIÓN DE RUTAS Y PARÁMETROS
# =============================================================================

# Directorio raíz del experimento (donde estamos parados)
ROOT_EXP = os.getcwd()

# Rutas de los proyectos (Un nivel arriba)
BASE_DIR_BL = os.path.abspath(os.path.join(ROOT_EXP, "../MDPI-EVOLMD"))
BASE_DIR_MO = os.path.abspath(os.path.join(ROOT_EXP, "../EVOLMD-MO"))

# Rutas Python VENV
VENV_BL = os.path.join(BASE_DIR_BL, "venv", "bin", "python")
VENV_MO = os.path.join(BASE_DIR_MO, "venv", "bin", "python")

# Scripts
SCRIPT_BL = "main_baseline_extended.py"
SCRIPT_MO = "main.py"

# Parámetros Genéticos (Iguales para ambos)
PARAMS = {
    "n": "100",
    "generaciones": "100",
    "k": "5",
    "elitismo": "5",
    "crossover": "0.8",
    "mutacion": "0.05"
}

# Configuración de Runs
N_RUNS = 2

# =============================================================================
# 3. FUNCIONES
# =============================================================================

def create_temp_ref_file(scenario_name, content):
    """Crea el archivo .txt temporal para que el script lo lea."""
    filename = f"ref_{scenario_name}.txt"
    path = os.path.join(ROOT_EXP, filename)
    with open(path, "w", encoding="utf-8") as f:
        f.write(content)
    return path

def run_process(system_type, scenario_name, run_idx):
    """
    system_type: 'ga_original' (Baseline) o 'ga_nuevo' (MO)
    """
    # 1. Definir carpeta de salida EXACTA
    # Estructura: ga_original / escenario1 / escenario1.1
    scenario_num = scenario_name.replace("escenario", "")
    run_folder_name = f"{scenario_name}.{run_idx}"
    
    output_dir = os.path.join(ROOT_EXP, system_type, scenario_name, run_folder_name)
    os.makedirs(output_dir, exist_ok=True)

    # 2. Crear archivo de referencia temporal
    ref_file_path = create_temp_ref_file(scenario_name, TEXTS_CONTENT[scenario_name])

    # 3. Preparar variables según sistema
    if system_type == "ga_original":
        python_exec = VENV_BL
        script = SCRIPT_BL
        cwd = BASE_DIR_BL
        label = "BASELINE"
    else:
        python_exec = VENV_MO
        script = SCRIPT_MO
        cwd = BASE_DIR_MO
        label = "MO-EVOLMD"

    # LOGICA DE SALTO (SKIP) ---
    # Si es ga_nuevo, escenario1, run 1 -> saltar (si ya lo hiciste antes y quieres conservarlo)
    # SI QUIERES CORRERLO DE NUEVO, COMENTA ESTAS LINEAS:
    # if system_type == "ga_nuevo" and scenario_name == "escenario1" and run_idx == 1:
    #     print(f"⏭️  SALTANDO {label} {scenario_name}.{run_idx} (Ya existe)")
    #     return
    # --------------------------

    print(f"\n🚀 [{label}] Iniciando {scenario_name} | Run {run_idx}")
    print(f"    📂 Salida: {output_dir}")
    print(f"    📄 Ref: {TEXTS_CONTENT[scenario_name][:30]}...")

    # 4. Comando
    cmd = [
        python_exec, "-u", script,
        "--n", PARAMS["n"],
        "--generaciones", PARAMS["generaciones"],
        "--texto-referencia", ref_file_path,
        "--outdir-base", output_dir,   # <--- CLAVE: Le decimos dónde guardar
        "--k", PARAMS["k"],
        "--num-elitismo", PARAMS["elitismo"],
        "--prob-crossover", PARAMS["crossover"],
        "--prob-mutacion", PARAMS["mutacion"]
    ]

    # 5. Ejecutar
    try:
        with open(os.path.join(output_dir, "stdout.log"), "w") as out, \
             open(os.path.join(output_dir, "stderr.log"), "w") as err:
            
            subprocess.run(cmd, cwd=cwd, check=True, stdout=out, stderr=err)
            
        print(f"✅ [{label}] {scenario_name}.{run_idx} TERMINADO.")
    
    except subprocess.CalledProcessError as e:
        print(f"❌ [{label}] {scenario_name}.{run_idx} FALLÓ. Revisa stderr.log en la carpeta.")

# =============================================================================
# 4. BUCLE PRINCIPAL
# =============================================================================

def main():
    print("===================================================")
    print(" EJECUCIONES COMPARATIVAS: Baseline vs MO-EVOLMD ")
    print("===================================================")
    
    scenarios = ["escenario1", "escenario2", "escenario3", "escenario4"]
    
    for sc in scenarios:
        print(f"\n🎬 --- {sc.upper()} ---")
        
        for r in range(1, N_RUNS + 1):
            # 1. Correr Baseline (ga_original)
            run_process("ga_original", sc, r)
            
            # 2. Correr MO (ga_nuevo)
            run_process("ga_nuevo", sc, r)

if __name__ == "__main__":
    main()