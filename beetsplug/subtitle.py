from __future__ import annotations

import re
from typing import TYPE_CHECKING

from beets import ui
from beets.plugins import BeetsPlugin

if TYPE_CHECKING:
    from beets.autotag.hooks import Info
    from beets.importer import ImportSession, ImportTask
    from beets.library import Item


expr = r"(.+)\(([^)]+)\)[^(]*$"


class SubtitlePlugin(BeetsPlugin):
    def __init__(self):
        super().__init__()

        self.config.add(
            {
                "auto": True,
                "after_choice": False,
                "keywords": [],
            }
        )

        """
        auto - Automatically extract subtitle to new import metadata.
        keywords - Keywords to identify subtitle.
        """

        self._command = ui.Subcommand(
            "subtitle",
            help="Extract and apply subtitle to metadata.",
        )

        if self.config["auto"].get(bool):
            if self.config["after_choice"].get(bool):
                self.import_stages = [self.imported]
            else:
                self.register_listener("trackinfo_received", self.received_info_handler)
                self.register_listener("albuminfo_received", self.received_info_handler)

    def received_info_handler(self, info: Info):
        """Calls subtitle for AlbumInfo or TrackInfo
        Processes the tracks field for AlbumInfo
        """
        self.set_subtitle(info)
        if isinstance(info, AlbumInfo):
            for track in info.tracks:
                self.set_subtitle(track)

    def commands(self) -> list[ui.Subcommand]:
        def func(lib, opts, args):
            write = ui.should_write()
            for item in lib.items(args):
                self._log.info(f"processing {item.title}:")
                self.set_subtitle(item)
                item.store()
                if write:
                    item.try_write()

        self._command.func = func
        return [self._command]

    def set_subtitle(self, item: Item | Info) -> None:
        og_title = getattr(item, "title", "")
        match = re.search(expr, og_title)
        if match and len(match.groups()) == 2:
            new_title = match.group(1)
            subtitle = match.group(2)
            if any(
                word in subtitle.lower()
                for word in set(self.config["keywords"].as_str_seq())
            ):
                setattr(item, "subtitle", subtitle)
                self._log.debug(f"setting subtitle {subtitle}")
                setattr(item, "title", match.group(1).strip())
                self._log.debug(f"changing title {og_title} -> {new_title}")

    def imported(self, session: ImportSession, task: ImportTask) -> None:
        """Import hook for setting subtitle on import."""
        for item in task.imported_items():
            try:
                self._log.debug(f"processing {item.title}")
                self.set_subtitle(item)
                item.store()
            except Exception as e:
                self._log.debug(f"setting subtitle exception {e}")
