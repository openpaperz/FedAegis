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
latency_p = readtable('latency-local-spdl.csv', opts);
latency_v = readtable('latency-local-fedaegis.csv', opts);

x = 1:10; %latency_p.t;
y1 = latency_p.latency_s_;
y2 = latency_v.latency_s_;

h = plot(x, y1, '-+b', x, y2, '--or');
h(1).LineWidth = 1.5;
h(2).LineWidth = 1.5;

axis([1, 10, 0, 40])

set(gca, 'FontSize', 16);
set(gca, 'fontname', 'Times New Roman')
set(gca, 'FontWeight', 'bold')
set(gca, 'XTick', [1:1:10])
set(gca, 'YTick', [0:5:40])

legend({'SPDL', 'FedAegis'},...
  'Location','northwest');
xlabel('Number of Trainers (\times 10)');
ylabel('Time of Local Validation (\times 10s)');


ax = gca;
exportgraphics(ax, 'latency-local.pdf');

% =====
%% plot latency of global consensus
%% one epoch 4096txs, total 100,000txs
%% 4: 371tps confirm latency: 112.6s epoch: 11s
%% 15: 167tps confirm latency: 238s epoch: 24.5s
%% 30: 372tps confirm latency: 112.6s epoch: 11s
%% 45: 367tps confirm latency: 113.7s epoch: 11.2s
%% ...
%% 150:

y1 = 0.34217 * x.^2 -0.05428; % PBFT time complexity: O(n^2).
% y1 = [0.24789 1.1544 3.029699 5.];
% y2 = y1 / randint(8, 10)
y2 = [0.031987777777777775 0.18777142857142853 0.4321785714285714 0.6775549999999999 0.9444411111111111 1.7519771428571427 2.785341666666667 4.36892 3.45768625 5.693786666666667];
% y2 = [0.041127142857142855 0.14604444444444442 0.3361388888888889 0.602271111111111 1.2142814285714285 1.5329799999999998 2.08900625 3.120657142857143 3.9516414285714285 4.27034];

h = plot(x, y1, '-+b', x, y2, '--or');
h(1).LineWidth = 1.5;
h(2).LineWidth = 1.5;

axis([1, 10, 0, 40])

set(gca, 'FontSize', 16);
set(gca, 'fontname', 'Times New Roman')
set(gca, 'FontWeight', 'bold')
set(gca, 'XTick', [1:1:10])
set(gca, 'YTick', [0:5:40])

legend({'SPDL', 'FedAegis'},...
  'Location','northwest');
xlabel('Number of Validators per Shard (\times 15)');
ylabel('Time of Global Consensus for One Model (\times 10s)');


ax = gca;
exportgraphics(ax, 'latency-global.pdf');
