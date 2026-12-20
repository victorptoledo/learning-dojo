# DORA Report

The previous lesson defined the four DORA metrics and computed them by hand from a month of
data. Here you write the script that does it from a deployment log, the way a platform team
would feed a dashboard: deployment frequency, lead time for changes, change failure rate and
time to restore. The interesting part is not the arithmetic but the edge cases: medians instead
of averages, a window with no deployments, and a failure that has not been restored yet.
Press **Enter** to create the kata folder and open it.
