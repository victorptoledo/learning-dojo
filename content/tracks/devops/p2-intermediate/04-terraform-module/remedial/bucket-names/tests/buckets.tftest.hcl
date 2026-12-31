variables {
  team    = "search"
  buckets = { logs = 7, index = 90 }
}

run "names_follow_the_rule" {
  command = plan

  assert {
    condition     = length(output.names) == 2 && lookup(output.names, "logs", "") == "acme-search-logs" && lookup(output.names, "index", "") == "acme-search-index"
    error_message = "names should be { index = acme-search-index, logs = acme-search-logs }"
  }
}

run "short_lived_is_sorted" {
  command = plan

  variables {
    buckets = { uploads = 1, logs = 7, cache = 2, index = 8 }
  }

  assert {
    condition     = join(",", output.short_lived) == "cache,logs,uploads"
    error_message = "short_lived should be cache, logs, uploads (7 days or less)"
  }
}

run "a_team_with_capitals_is_rejected" {
  command = plan

  variables {
    team = "Search"
  }

  expect_failures = [var.team]
}

run "a_team_with_13_letters_is_rejected" {
  command = plan

  variables {
    team = "abcdefghijklm"
  }

  expect_failures = [var.team]
}

run "no_buckets_is_rejected" {
  command = plan

  variables {
    buckets = {}
  }

  expect_failures = [var.buckets]
}

run "zero_days_is_rejected" {
  command = plan

  variables {
    buckets = { logs = 7, cache = 0 }
  }

  expect_failures = [var.buckets]
}
