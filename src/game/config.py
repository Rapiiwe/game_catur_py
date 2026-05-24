from dataclasses import dataclass, field

TIME_OPTIONS = (0, 10, 20, 30, 40)  # 0 = tanpa batas


@dataclass
class GameConfig:
    mode: str = "local"   # "local" | "ai" | "online"
    player_color: str = "white"
    ai_difficulty: str = "medium"
    time_minutes: int = 10  # menit per pemain; 0 = tanpa batas

    # Online-specific
    online_role: str = ""   # "host" | "join"
    host_ip: str = ""       # diisi saat role == "join"

    @property
    def ai_color(self) -> str:
        return "black" if self.player_color == "white" else "white"

    @classmethod
    def local_two_player(cls, time_minutes: int = 10) -> "GameConfig":
        return cls(mode="local", player_color="white", time_minutes=time_minutes)

    @classmethod
    def online_host(cls, time_minutes: int = 10) -> "GameConfig":
        return cls(mode="online", player_color="white",
                   online_role="host", time_minutes=time_minutes)

    @classmethod
    def online_join(cls, host_ip: str, time_minutes: int = 10) -> "GameConfig":
        return cls(mode="online", player_color="black",
                   online_role="join", host_ip=host_ip,
                   time_minutes=time_minutes)

    def is_ai_mode(self) -> bool:
        return self.mode == "ai"

    def is_online_mode(self) -> bool:
        return self.mode == "online"

    def has_clock(self) -> bool:
        return self.time_minutes > 0
