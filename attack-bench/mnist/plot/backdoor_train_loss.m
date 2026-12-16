x = 10:10:200;
my = [1.716, 1.455, 1.266, 1.14, 1.029, 0.9417, 0.8808, 0.8226, 0.7787, 0.7473, 0.7169, 0.6914, 0.6711, 0.6511, 0.6345, 0.6175, 0.5968, 0.5815, 0.5692, 0.5572];
krum = [1.897, 1.775, 1.597, 1.58, 1.531, 1.538, 1.527, 1.59, 1.576, 1.651, 1.677, 1.764, 1.757, 1.843, 1.893, 1.878, 1.953, 2.041, 2.051, 2.122];
user = [1.935, 1.843, 1.699, 1.734, 1.729, 1.731, 1.759, 1.794, 1.859, 1.947, 2.009, 2.053, 2.083, 2.147, 2.177, 2.221, 2.236, 2.315, 2.359, 2.387];
avg = [1.936, 1.82, 1.677, 1.647, 1.607, 1.578, 1.565, 1.567, 1.577, 1.627, 1.647, 1.688, 1.703, 1.739, 1.77, 1.81, 1.806, 1.866, 1.888, 1.918];
dp = [2.023, 2.009, 1.767, 1.656, 1.663, 1.603, 1.566, 1.594, 1.586, 1.602, 1.900, 1.570, 1.555, 1.809, 2.008, 1.595, 2.001, 1.994, 1.842, 2.003];

colors = [
0  114  189;
237  177   32;
119  172   48;
217   83   25;
77   77   77;];
colors = colors/255;
mc = colors(4, :); % myagg
kc = colors(3, :); % krum
uc = colors(2, :); % udp
ac = colors(1, :); % avg
dpc = colors(5, :); % dp-brem

% mc = [62, 107, 7] / 255;
% kc = [237, 177, 32] / 255;
% uc = [126, 47, 142] / 255;
% ac = [217, 83, 25] / 255;
% Create a new figure.
% figure;

% Set the figure aspect ratio, for example 16:9.
desiredAspectRatio = 7.7/6;
width = 6; % Set the figure width.
height = width / desiredAspectRatio; % Calculate the height from the aspect ratio.
set(gcf, 'Position', [100, 100, width * 100, height * 100]); % Set the figure window position and size.

% Plot four lines, set their colors, styles, and widths, and add labels.
plot(x, my, '-', 'Marker', '^', 'Color', mc, 'LineWidth', 1.5, 'DisplayName', 'FedAegis');
hold on; % Keep the current plot to add more lines.

plot(x, krum, '-.', 'Marker', 'v', 'Color', kc, 'LineWidth', 1.5, 'DisplayName', 'Multi-Krum');
plot(x, user, ':', 'Marker', 'o', 'Color', uc, 'LineWidth', 1.5, 'DisplayName', 'UDP-FL');
plot(x, avg, '--', 'Marker', 's', 'Color', ac, 'LineWidth', 1.5, 'DisplayName', 'FedAvg');
plot(x, dp, '-', 'Marker', 'd', 'Color', dpc, 'LineWidth', 1.5, 'DisplayName', 'DP-BREM');

lgd = legend('FontWeight', 'bold');
lgd.Position = [0.72, 0.29, 0.06, 0.25];

set(gca, 'FontSize', 28, 'Fontname', 'Times New Roman', 'FontWeight', 'bold');

xlabel('Number of Training Rounds', 'FontWeight', 'bold');
ylabel('Training Loss', 'FontWeight', 'bold');
xlim([10, 205]); % Set the axis limits.
xticks(25:25:205); % Set the tick positions.
ylim([0.4, 2.5]); % Set the axis limits.
yticks(0.4:0.4:2.5); % Set the tick positions.

exportgraphics(gcf, './image/mnist_backdoor_train_loss.pdf', 'ContentType', 'vector', 'BackgroundColor', 'none');
hold off;
