# Behind the Proxy

The lesson covered web servers, reverse proxies and the twelve-factor app. Here you write
the two pieces of a service that meet them: configuration read from the environment that
reports every problem at once and never logs a password, and the code that finds the real
client address, scheme and host behind a chain of proxies without trusting headers anyone
can forge. Press **Enter** to create the kata folder and open it.
