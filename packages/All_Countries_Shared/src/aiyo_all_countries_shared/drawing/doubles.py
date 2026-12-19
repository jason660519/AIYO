from shutil import copyfile

from . import Publication


class OfflinePublisher:
    def publish(self, source, output):
        copyfile(source, output)
        return Publication(1, "offline", ())
