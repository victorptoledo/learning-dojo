SELECT name, round((sent_lsn - replay_lsn) / 1024 ^ 2) AS behind_mb
FROM replicas
ORDER BY behind_mb DESC NULLS LAST, name;
