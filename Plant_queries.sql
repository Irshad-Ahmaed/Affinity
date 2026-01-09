--
-- a) How many types of Acacia plants can be found in the taxonomy table of the dataset? 
--
select t.* from Rfam.taxonomy AS t
where species LIKE 'Acacia%'

--
-- b) Which type of wheat has the longest DNA sequence? (hint: use the rfamseq and the taxonomy tables)
--

SELECT 
    t.species,
    r.length
FROM rfamseq r
JOIN taxonomy t ON r.ncbi_id = t.ncbi_id
WHERE t.species LIKE 'Triticum%'
ORDER BY r.length DESC
LIMIT 1;

--
-- c) We want to paginate a list of the family names and their longest DNA sequence lengths (in descending order of length) where only families that have DNA sequence lengths greater than 1,000,000 are included. Give a query that will return the 9th page when there are 15 results per page. (hint: we need the family accession ID, family name and the maximum length in the results)
--
-- I can't find the Answer