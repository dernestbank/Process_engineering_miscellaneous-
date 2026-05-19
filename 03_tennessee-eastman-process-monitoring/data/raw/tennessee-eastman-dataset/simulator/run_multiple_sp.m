i = 0;
while i ~= 50
    try
        run('Mode_1_custom_sp_init.m');
    catch ME
        warning('Iteration %d failed: %s', i, ME.message);
    end
    i = i + 1;
end