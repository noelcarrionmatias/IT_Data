from dotenv import load_dotenv
import os
from pathlib import Path
from huggingface_hub import HfApi, hf_hub_download


load_dotenv()


class DatasetHF:

    def __init__(
        self,
        usuario="noelcarrionmatias",
        repositorio="meteorologia_spain"
    ):
        self.usuario = usuario
        self.repositorio = repositorio
        self.token_w = os.getenv("HF_TK_WRITE")
        self.token_r = os.getenv("HF_TK_READ")

        self.api = HfApi()

    @property
    def repo_id(self):
        return f"{self.usuario}/{self.repositorio}"

    def escribir_archivo(self, ruta, nombre_archivo):

        ruta_archivo = Path(ruta) / nombre_archivo

        self.api.upload_file(
            path_or_fileobj=str(ruta_archivo),
            path_in_repo=nombre_archivo,
            repo_id=self.repo_id,
            repo_type="dataset",
            token=self.token_w
        )

        print(f"{nombre_archivo} cargado correctamente")

    def leer_archivo(self, ruta, nombre_archivo):

        return hf_hub_download(
            repo_id=self.repo_id,
            filename=str(Path(ruta) / nombre_archivo),
            repo_type="dataset",
            token=self.token_r
        )

    def listar_archivos(self):

        archivos = self.api.list_repo_files(
            repo_id=self.repo_id,
            repo_type="dataset",
            token=self.token_r
        )

        return archivos
