variables {
  environment = "prod"
  budget      = 600
  servers = {
    web = { size = "medium", count = 2 }
    db  = { size = "large", count = 1 }
  }
}

run "adds_up_the_cost" {
  command = plan

  assert {
    condition     = output.monthly_cost == 360
    error_message = "2 medium and 1 large cost 360"
  }
  assert {
    condition     = lookup(output.cost_by_server, "web", 0) == 120 && lookup(output.cost_by_server, "db", 0) == 240
    error_message = "web costs 120 and db costs 240"
  }
}

run "the_budget_may_be_used_up" {
  command = plan

  variables {
    budget = 360
  }

  assert {
    condition     = output.monthly_cost == 360
    error_message = "a cost equal to the budget is allowed"
  }
}

run "no_servers_cost_nothing" {
  command = plan

  variables {
    servers = {}
    budget  = 0
  }

  assert {
    condition     = output.monthly_cost == 0
    error_message = "without servers the cost is 0"
  }
}

run "over_budget_is_rejected" {
  command = plan

  variables {
    budget = 359
  }

  expect_failures = [var.budget]
}

run "an_unknown_size_is_rejected" {
  command = plan

  variables {
    servers = { web = { size = "huge", count = 1 } }
  }

  expect_failures = [var.servers]
}

run "large_servers_in_dev_are_rejected" {
  command = plan

  variables {
    environment = "dev"
  }

  expect_failures = [var.servers]
}

run "medium_servers_in_dev_are_fine" {
  command = plan

  variables {
    environment = "dev"
    servers     = { web = { size = "medium", count = 1 } }
  }

  assert {
    condition     = output.monthly_cost == 60
    error_message = "one medium server costs 60"
  }
}

run "an_unknown_environment_is_rejected" {
  command = plan

  variables {
    environment = "production"
  }

  expect_failures = [var.environment]
}
