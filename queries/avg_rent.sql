-- what is the average rent paid per city

select 
  avg(rent)
from 
  sample_data --TODO: Use sql server to store this data
group by 
  city 
