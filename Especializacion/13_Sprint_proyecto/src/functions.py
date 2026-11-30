from dotenv import load_dotenv
import os
from huggingface_hub import HfApi, hf_hub_download
import pathlib


api = HfApi()

load_dotenv()

token_w = os.getenv("HF_TK_WRITE")
token_r = os.getenv("HF_TK_READ")

def escribir_archivo(ruta, nombre_archivo, repositorio="meteorologia_spain"):
    api.upload_file(
    path_or_fileobj=pathlib.Path(ruta)/nombre_archivo,
    path_in_repo=nombre_archivo,
    repo_id=pathlib.Path("noelcarrionmatias")/repositorio,
    repo_type="dataset",
    token=token_w)

    print(f"{nombre_archivo} cargado correctamente")

def leer_archivo(ruta, nombre_archivo, repositorio="meteorologia_spain"):
    archivo = hf_hub_download(
    repo_id=pathlib.Path("noelcarrionmatias")/repositorio,
    filename=pathlib.Path(ruta)/nombre_archivo,
    repo_type="dataset",
    token=token_r)

    return archivo


def listar_archivos(repositorio="meteorologia_spain"):
    
    archivos = api.list_repo_files(
        repo_id=pathlib.Path("noelcarrionmatias")/repositorio,
        repo_type="dataset",
        token=token_r
    )

    for archivo in archivos:
        print(archivo)