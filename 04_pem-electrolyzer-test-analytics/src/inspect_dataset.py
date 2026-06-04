import zipfile,csv,collections
z=zipfile.ZipFile('/data/pem_water_electrolysis_degradation_data.zip')
with z.open('Reference_dataset.csv') as f:
    r=csv.DictReader((b.decode('utf-8') for b in f))
    types=collections.Counter(); ctr=collections.Counter(); first=[]; n=0
    for row in r:
        n+=1
        t=row['measurement_type']; types[t]+=1; ctr[(t,row['measurement_type_counter'])]+=1
        if t=='POL_GEIS' and row['freq in Hz']=='' and len(first)<100:
            first.append((float(row['elapsed time in s']),float(row['I in mA']),float(row['E in V']),row['measurement_type_counter']))
print('rows',n)
print('types',types)
print('POL counters',sorted({int(float(k[1])) for k in ctr if k[0]=='POL_GEIS'}))
print('sample',first)
