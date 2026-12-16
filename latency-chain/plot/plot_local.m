% newcolors = colororder;
% newcolors([1 5], :) = newcolors([5 1], :);
% newcolors([2 3], :) = newcolors([3 2], :);
% colororder(newcolors);


%% plot latency of local validation
% y1 = lambda x: 3.8*x+0.39
% y2 = y1 / 9

varNames = {'t','latency(s)'};
varTypes = {'string','double'};
delimiter = ',';
dataStartLine = 2;
extraColRule = 'ignore';
opts = delimitedTextImportOptions('VariableNames',varNames,...
  'VariableTypes',varTypes,...
  'Delimiter',delimiter,...
  'DataLines', dataStartLine,...
  'ExtraColumnsRule',extraColRule);
% latency_p = readtable('latency-local-spdl.csv', opts);
% latency_v = readtable('latency-local-fedaegis.csv', opts);
latency_spdl = [0.00739506721496582, 0.017715298891067505, 0.04333336997032165, 0.06486715102195739, 0.09986692237854004, 0.13806218695640565, 0.1850968222618103, 0.2520272035598755, 0.29717306303977964, 0.3819510552883148];
latency_my = [0.0030866804838180534, 0.006013080382347106, 0.007907778525352472, 0.011126466727256763, 0.013437195062637313, 0.015720142722129828, 0.01855437469482425, 0.021276293396949753, 0.02326145527362823, 0.025893036961555503];

x = 10:10:100; %latency_p.t;
y1 = latency_spdl;
y2 = latency_my;

h = plot(x, y1, '-+b', x, y2, '--or');
h(1).LineWidth = 1.5;
h(2).LineWidth = 1.5;

axis([10, 100, 0, 0.45])

set(gca, 'FontSize', 24);
set(gca, 'fontname', 'Times New Roman')
set(gca, 'FontWeight', 'bold')
set(gca, 'XTick', [10:20:100])
set(gca, 'YTick', [0:0.1:0.4])

legend({'SPDL', 'FedAegis'},...
  'Location','northwest');
xlabel('Number of Trainers');
ylabel('Latency of Local Validation (s)');


ax = gca;
exportgraphics(ax, 'image/latency-local.pdf');



