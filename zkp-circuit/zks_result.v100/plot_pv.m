newcolors = colororder;
newcolors([1 5], :) = newcolors([5 1], :);
newcolors([2 3], :) = newcolors([3 2], :);
colororder(newcolors);

desiredAspectRatio = 6.8/6;
width = 6; % Set the figure width.
height = width / desiredAspectRatio; % Calculate the height from the aspect ratio.
set(gcf, 'Position', [100, 100, width * 100, height * 100]); % Set the figure window position and size.

%% plot latency with k

varNames = {'k','latency(s)'};
varTypes = {'string','double'};
delimiter = ',';
dataStartLine = 2;
extraColRule = 'ignore';
opts = delimitedTextImportOptions('VariableNames',varNames,...
  'VariableTypes',varTypes,...
  'Delimiter',delimiter,...
  'DataLines', dataStartLine,...
  'ExtraColumnsRule',extraColRule);
latency_p = readtable('latency-prover-k.csv', opts);
latency_v = readtable('latency-verifier-k.csv', opts);

y = [latency_p.latency_s_ latency_v.latency_s_];

b = bar(latency_p.k, y);

xtips1 = b(1).XEndPoints;
ytips1 = b(1).YEndPoints;
labels1 = sprintfc('%.1f', b(1).YData);
text(xtips1,ytips1,labels1,'HorizontalAlignment','center',...
  'VerticalAlignment','bottom', 'FontName', 'Times New Roman', 'FontSize', 22)
xtips2 = b(2).XEndPoints;
ytips2 = b(2).YEndPoints;
labels2 = sprintfc('%.1f', b(2).YData);
text(xtips2,ytips2,labels2,'HorizontalAlignment','center',...
  'VerticalAlignment','bottom', 'FontName', 'Times New Roman', 'FontSize', 22)

legend({'Prover latency','Verifier latency'},...
  'Location','northwest');
xlabel('K smaples on X=3');
ylabel('Latency (s)');

set(gca, 'FontSize', 28);
set(gca, 'fontname', 'Times New Roman')
set(gca, 'FontWeight', 'bold')
ax = gca;
exportgraphics(ax, 'latency-pv-k.pdf');

% =====
%% plot latency with n

varNames = {'n','latency(s)'};
varTypes = {'string','double'};
delimiter = ',';
dataStartLine = 2;
extraColRule = 'ignore';
opts = delimitedTextImportOptions('VariableNames',varNames,...
  'VariableTypes',varTypes,...
  'Delimiter',delimiter,...
  'DataLines', dataStartLine,...
  'ExtraColumnsRule',extraColRule);
latency_p = readtable('latency-prover-n.csv', opts);
latency_v = readtable('latency-verifier-n.csv', opts);

y = [latency_p.latency_s_ latency_v.latency_s_];

b = bar(latency_p.n, y);

xtips1 = b(1).XEndPoints;
ytips1 = b(1).YEndPoints;
labels1 = sprintfc('%.1f', b(1).YData);
text(xtips1,ytips1,labels1,'HorizontalAlignment','center',...
  'VerticalAlignment','bottom', 'FontName', 'Times New Roman', 'FontSize', 22) % Text above the bars.
xtips2 = b(2).XEndPoints;
ytips2 = b(2).YEndPoints;
labels2 = sprintfc('%.1f', b(2).YData);
text(xtips2,ytips2,labels2,'HorizontalAlignment','center',...
  'VerticalAlignment','bottom', 'FontName', 'Times New Roman', 'FontSize', 22)

legend({'Prover latency','Verifier latency'},...
  'Location','northwest');
xlabel('X randomness on K=4');
ylabel('Latency (s)');

set(gca, 'FontSize', 28);
set(gca, 'fontname', 'Times New Roman')
set(gca, 'FontWeight', 'bold')
ax = gca;
exportgraphics(ax, 'latency-pv-n.pdf');
