from deps_object_storage import FileAlreadyExists, FileNotFound, ObjectStorage


class FakeStorageService(ObjectStorage):
    def __init__(self):
        self.storage_dict = {}

    def download(self, path: str) -> bytes:
        if path not in self.storage_dict:
            raise FileNotFound(path)
        return self.storage_dict[path]

    def delete(self, path: str) -> None:
        if path in self.storage_dict:
            del self.storage_dict[path]
        else:
            raise FileNotFound(path)

    def upload(self, path: str, content: bytes, replace_if_exists: bool) -> str:
        if not replace_if_exists and path in self.storage_dict:
            raise FileAlreadyExists(path)
        self.storage_dict[path] = content

        return path
